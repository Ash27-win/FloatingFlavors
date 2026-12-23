package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "route_cache")
data class RouteCacheEntity(
    @PrimaryKey val orderId: Int,
    val encodedPolyline: String, // You can store GeoJSON or Encoded Polyline here
    val totalDistanceKm: Double,
    val totalEtaMinutes: Int,
    val timestamp: Long
)
