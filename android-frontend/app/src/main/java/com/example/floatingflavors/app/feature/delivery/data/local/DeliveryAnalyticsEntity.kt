package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * Room Entity for storing per-delivery performance telemetry.
 *
 * This data is silently collected during every delivery run and batch-uploaded
 * to the PHP backend once the order is marked complete, enabling:
 *  - AI-powered rider performance scoring
 *  - Hotspot congestion mapping for the dispatcher
 *  - Predictive ETA calibration for future orders
 */
@Entity(tableName = "delivery_analytics")
data class DeliveryAnalyticsEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,

    /** The order being delivered */
    val orderId: Int,

    /** Rider account ID for multi-rider analytics */
    val riderId: Int,

    /**
     * Latitude of the detected delay hotspot.
     * A hotspot is any point where speed < 5 km/h for > 60 seconds.
     */
    val hotspotLat: Double,
    val hotspotLng: Double,

    /** Duration of the delay at this hotspot in seconds */
    val delayDurationSeconds: Int,

    /** Average speed of the rider during this delivery leg (km/h) */
    val averageSpeedKmh: Double,

    /** Peak speed during this delivery leg (km/h) */
    val peakSpeedKmh: Double,

    /** Total distance travelled during this leg (km) */
    val totalDistanceKm: Double,

    /** True if the rider deviated from the planned route at least once */
    val hadDeviation: Boolean,

    /** Number of times the route was automatically recalculated */
    val rerouteCount: Int,

    /** Unix timestamp (ms) when this telemetry record was captured */
    val capturedAtMs: Long = System.currentTimeMillis(),

    /** Whether this record has been successfully uploaded to the backend */
    val isUploaded: Boolean = false
)
