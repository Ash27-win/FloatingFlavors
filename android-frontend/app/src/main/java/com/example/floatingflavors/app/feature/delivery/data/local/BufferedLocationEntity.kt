package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "buffered_locations")
data class BufferedLocationEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val orderId: Int,
    val deliveryPartnerId: Int,
    val latitude: Double,
    val longitude: Double,
    val bearing: Float,
    val timestamp: Long
)
