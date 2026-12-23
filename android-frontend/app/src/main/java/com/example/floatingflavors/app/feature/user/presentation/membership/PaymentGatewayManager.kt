package com.example.floatingflavors.app.feature.user.presentation.membership

import android.content.Intent
import android.net.Uri

object PaymentGatewayManager {

    private const val PAYEE_UPI = "9566617191@okbizaxis"
    private const val PAYEE_NAME = "Floating Flavors"

    fun buildUpiIntent(
        amount: Double,
        referenceId: String,
        planCode: String
    ): Intent {
        val note = "Activate Membership Plan - $planCode"
        val uri = Uri.parse(
            "upi://pay" +
                    "?pa=$PAYEE_UPI" +
                    "&pn=${Uri.encode(PAYEE_NAME)}" +
                    "&tn=${Uri.encode(note)}" +
                    "&tr=$referenceId" +
                    "&am=$amount" +
                    "&cu=INR"
        )
        return Intent(Intent.ACTION_VIEW, uri)
    }
}
