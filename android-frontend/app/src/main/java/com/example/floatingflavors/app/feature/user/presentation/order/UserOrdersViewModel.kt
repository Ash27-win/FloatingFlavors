package com.example.floatingflavors.app.feature.user.presentation.order

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.floatingflavors.app.feature.orders.data.OrdersRepository
import com.example.floatingflavors.app.feature.user.data.booking.BookingRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class UserOrdersViewModel(
    private val ordersRepository: OrdersRepository,
    private val bookingRepository: BookingRepository,
    private val userId: Int
) : ViewModel() {

    private val _activeOrders = MutableStateFlow<List<UserOrderUiModel>>(emptyList())
    val activeOrders: StateFlow<List<UserOrderUiModel>> = _activeOrders

    private val _pastOrders = MutableStateFlow<List<UserOrderUiModel>>(emptyList())
    val pastOrders: StateFlow<List<UserOrderUiModel>> = _pastOrders

    private val _isLoading = MutableStateFlow(true)
    val isLoading: StateFlow<Boolean> = _isLoading

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error

    init {
        loadUserOrders()
    }

    fun retry() = loadUserOrders()

    private fun loadUserOrders() {
        viewModelScope.launch {
            _isLoading.value = true
            _error.value = null

            try {
                val active = mutableListOf<UserOrderUiModel>()
                val past = mutableListOf<UserOrderUiModel>()

                /* ---------- NORMAL ORDERS ---------- */
                ordersRepository.getOrders(userId).data.orEmpty().forEach { order ->

                    val ui = UserOrderUiModel(
                        orderId = order.id ?: "",
                        dateTime = order.time_ago ?: order.created_at.orEmpty(),
                        items = order.items.orEmpty().map {
                            "${it.qty ?: 0} x ${it.name.orEmpty()}"
                        },
                        status = order.status ?: "pending",
                        amount = "₹${order.amount ?: "0"}",
                        isEvent = false,
                        paymentMethod = order.payment_method,
                        transactionId = order.txn_id
                    )

                    when (ui.status.lowercase()) {
                        "pending",
                        "confirmed",
                        "preparing",
                        "out_for_delivery" -> active.add(ui)
                        else -> past.add(ui)
                    }
                }

                /* ---------- EVENT BOOKING ---------- */
                // Repository already catches its own failures; a missing booking is not an error.
                bookingRepository.getUserActiveBooking(userId)?.let { booking ->

                    val bookingUi = UserOrderUiModel(
                        orderId = "CAT${booking.booking_id}",
                        dateTime = booking.event_date ?: "",
                        items = listOf(
                            "${booking.people_count ?: 0} x ${booking.event_type.orEmpty()} Catering Pack"
                        ),
                        status = booking.status ?: "confirmed",
                        amount = "₹0",
                        isEvent = true,
                        paymentMethod = booking.payment_method,
                        transactionId = booking.txn_id
                    )

                    // Backend statuses: PENDING / CONFIRMED / CANCELLED (never "completed")
                    when (bookingUi.status.lowercase()) {
                        "cancelled", "completed" -> past.add(bookingUi)
                        else -> active.add(bookingUi)
                    }
                }

                _activeOrders.value = active
                _pastOrders.value = past
            } catch (e: retrofit2.HttpException) {
                _error.value = when (e.code()) {
                    401 -> "Your session has expired. Please log in again."
                    403 -> "You are not allowed to view these orders."
                    in 500..599 -> "Server error. Please try again later."
                    else -> "Unable to load orders (HTTP ${e.code()})."
                }
            } catch (e: java.io.IOException) {
                _error.value = "No internet connection. Please check your network and try again."
            } catch (e: Exception) {
                _error.value = "Something went wrong while loading your orders."
            } finally {
                _isLoading.value = false
            }
        }
    }
}