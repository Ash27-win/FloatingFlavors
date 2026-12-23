package com.example.floatingflavors.app.feature.user.presentation.membership

import android.content.Context
import android.content.Intent
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.floatingflavors.app.core.network.NetworkClient
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.launch

sealed class PaymentState {
    object Idle : PaymentState()
    object CreatingTransaction : PaymentState()
    data class TransactionCreated(val intent: Intent, val referenceId: String) : PaymentState()
    object Processing : PaymentState()
    object PaymentCancelled : PaymentState()
    data class VerificationFailed(val reason: String) : PaymentState()
    object NetworkError : PaymentState()
    object Success : PaymentState()
}

class PaymentViewModel(
    context: Context,
    private val membershipManager: MembershipManager = MembershipManager(context.applicationContext)
) : ViewModel() {

    private val appContext = context.applicationContext

    private val _paymentState = MutableSharedFlow<PaymentState>(replay = 0)
    val paymentState: SharedFlow<PaymentState> = _paymentState.asSharedFlow()

    fun setPaymentState(state: PaymentState) {
        viewModelScope.launch {
            _paymentState.emit(state)
        }
    }

    fun subscribeMembership(userId: Int, planId: Int, planCode: String) {
        viewModelScope.launch {
            _paymentState.emit(PaymentState.CreatingTransaction)
            try {
                val response = NetworkClient.membershipApi.subscribeMembership(userId, planId)
                if (response.success && response.reference_id != null && response.amount != null) {
                    val intent = PaymentGatewayManager.buildUpiIntent(
                        amount = response.amount,
                        referenceId = response.reference_id,
                        planCode = planCode
                    )
                    _paymentState.emit(PaymentState.TransactionCreated(intent, response.reference_id))
                } else {
                    _paymentState.emit(PaymentState.VerificationFailed(response.message ?: "Failed to initiate subscription"))
                }
            } catch (e: Exception) {
                e.printStackTrace()
                _paymentState.emit(PaymentState.NetworkError)
            }
        }
    }

    fun verifyPayment(userId: Int, referenceId: String, status: String) {
        viewModelScope.launch {
            _paymentState.emit(PaymentState.Processing)
            try {
                val response = NetworkClient.membershipApi.verifyPayment(referenceId, status)
                if (response.success) {
                    // Update DataStore cache
                    membershipManager.refreshMembershipState(userId)
                    _paymentState.emit(PaymentState.Success)
                } else {
                    _paymentState.emit(PaymentState.VerificationFailed(response.message ?: "Payment verification failed"))
                }
            } catch (e: Exception) {
                e.printStackTrace()
                _paymentState.emit(PaymentState.NetworkError)
            }
        }
    }
}
