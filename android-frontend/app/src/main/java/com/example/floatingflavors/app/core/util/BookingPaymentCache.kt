package com.example.floatingflavors.app.core.util

import android.content.Context

data class CachedPaymentInfo(
    val txnId: String,
    val method: String
)

/**
 * Lightweight local cache for the real transaction ID generated during booking checkout
 * (`CheckoutPaymentViewModel`). Keeps the real txnId visible on the user's Orders and
 * Order Details screens even while the backend order-list/detail endpoints do not yet
 * join `payment_transactions`.
 */
object BookingPaymentCache {
    private const val PREFS = "booking_payment_cache"

    fun save(context: Context, bookingId: String, txnId: String, method: String) {
        val cleanId = bookingId.removePrefix("CAT").trim()
        if (cleanId.isEmpty() || txnId.isBlank()) return
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit()
            .putString("txn_$cleanId", txnId)
            .putString("method_$cleanId", method)
            .apply()
    }

    fun get(context: Context, orderOrBookingId: String?): CachedPaymentInfo? {
        if (orderOrBookingId.isNullOrBlank()) return null
        val cleanId = orderOrBookingId.removePrefix("CAT").trim()
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val txn = prefs.getString("txn_$cleanId", null)?.takeIf { it.isNotBlank() } ?: return null
        val method = prefs.getString("method_$cleanId", null).orEmpty()
        return CachedPaymentInfo(txnId = txn, method = method)
    }
}
