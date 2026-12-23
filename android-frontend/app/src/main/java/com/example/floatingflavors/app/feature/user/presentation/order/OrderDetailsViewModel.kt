package com.example.floatingflavors.app.feature.user.presentation.order

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.floatingflavors.app.core.network.NetworkClient
import com.example.floatingflavors.app.feature.user.data.booking.BookingRepository
import com.example.floatingflavors.app.feature.user.data.order.UserOrdersRepository
import com.example.floatingflavors.app.feature.user.data.order.dto.UserOrderDetailDto
import com.example.floatingflavors.app.feature.user.data.order.dto.UserOrderDetailItemDto
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import retrofit2.HttpException
import java.io.IOException

/**
 * UI state for the User Order Details screen.
 * Every backend failure (404/400/401/403/500, connection loss, invalid JSON)
 * is mapped to [Error] so an API exception can never crash the app.
 */
sealed interface OrderDetailsUiState {
    data object Loading : OrderDetailsUiState
    data class Success(val order: UserOrderDetailDto) : OrderDetailsUiState
    data class Error(val message: String) : OrderDetailsUiState
}

class OrderDetailsViewModel(
    private val ordersRepo: UserOrdersRepository,
    private val userId: Int,
    private val bookingRepo: BookingRepository = BookingRepository(NetworkClient.bookingApi)
) : ViewModel() {

    private val _state = MutableStateFlow<OrderDetailsUiState>(OrderDetailsUiState.Loading)
    val state: StateFlow<OrderDetailsUiState> = _state

    /** Last requested order id, kept so Retry re-issues the same request. */
    private var lastOrderId: String? = null

    fun load(orderId: String) {
        lastOrderId = orderId
        viewModelScope.launch {
            _state.value = OrderDetailsUiState.Loading

            // Event bookings use synthetic ids like "CAT13". Load from booking endpoints.
            if (orderId.startsWith("CAT", ignoreCase = true)) {
                try {
                    val booking = bookingRepo.getUserActiveBooking(userId)
                    if (booking != null) {
                        val items = listOf(
                            UserOrderDetailItemDto(
                                name = "${booking.event_type ?: "Event"} Catering Pack",
                                qty = booking.people_count ?: 1
                            )
                        )
                        val addressSummary = listOfNotNull(
                            booking.event_name?.takeIf { it.isNotBlank() },
                            booking.event_date?.takeIf { it.isNotBlank() }?.let { "Date: $it" },
                            booking.event_time?.takeIf { it.isNotBlank() }?.let { "Time: $it" },
                            booking.notes?.takeIf { it.isNotBlank() }
                        ).joinToString(" • ").ifBlank { "Event Booking" }

                        _state.value = OrderDetailsUiState.Success(
                            UserOrderDetailDto(
                                id = orderId,
                                customer_name = booking.contact_person ?: booking.company_name ?: "Event Guest",
                                items = items,
                                status = booking.status ?: "CONFIRMED",
                                reject_reason = null,
                                created_at = booking.created_at ?: booking.event_date,
                                time_ago = booking.event_date,
                                amount = "0",
                                delivery_address = addressSummary,
                                payment_method = booking.payment_method,
                                txn_id = booking.txn_id
                            )
                        )
                    } else {
                        _state.value = OrderDetailsUiState.Error("Event booking #$orderId was not found.")
                    }
                } catch (e: Exception) {
                    _state.value = OrderDetailsUiState.Error("Unable to load event booking #$orderId.")
                }
                return@launch
            }

            try {
                val order = ordersRepo.getOrderDetailsScreen(orderId)
                _state.value = if (order != null) {
                    OrderDetailsUiState.Success(order)
                } else {
                    OrderDetailsUiState.Error("Order #$orderId was not found.")
                }
            } catch (e: HttpException) {
                _state.value = OrderDetailsUiState.Error(messageFor(e))
            } catch (e: IOException) {
                _state.value = OrderDetailsUiState.Error(
                    "No internet connection. Please check your network and try again."
                )
            } catch (e: Exception) {
                // Invalid JSON / unexpected payload / any other failure
                _state.value = OrderDetailsUiState.Error(
                    "Something went wrong while loading this order. Please try again."
                )
            }
        }
    }

    fun retry() {
        lastOrderId?.let { load(it) }
    }

    private fun messageFor(e: HttpException): String = when (e.code()) {
        400 -> "Invalid order reference."
        401 -> "Your session has expired. Please log in again."
        403 -> "You are not allowed to view this order."
        404 -> "Order not found. It may have been removed."
        in 500..599 -> "Server error. Please try again later."
        else -> "Unable to load the order (HTTP ${e.code()})."
    }
}
