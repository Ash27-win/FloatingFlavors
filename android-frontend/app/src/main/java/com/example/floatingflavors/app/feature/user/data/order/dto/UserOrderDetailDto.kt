package com.example.floatingflavors.app.feature.user.data.order.dto

data class UserOrderDetailDto(
    val id: String?,
    val customer_name: String?,
    val items: List<UserOrderDetailItemDto>?,
    val status: String?,
    @com.google.gson.annotations.SerializedName("reject_reason") val reject_reason: String? = null,
    val created_at: String?,
    val time_ago: String?,
    val amount: String?,
    val delivery_address: String?,
    @com.google.gson.annotations.SerializedName("payment_method") val payment_method: String? = null,
    @com.google.gson.annotations.SerializedName("txn_id") val txn_id: String? = null
)
