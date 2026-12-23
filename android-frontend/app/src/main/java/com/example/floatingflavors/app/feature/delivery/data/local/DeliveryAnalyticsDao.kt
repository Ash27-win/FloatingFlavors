package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query

/**
 * DAO for the delivery analytics Room table.
 *
 * Supports:
 *  - Inserting telemetry events silently during delivery
 *  - Querying pending (un-uploaded) records for the batch uploader
 *  - Marking records as uploaded after successful sync
 *  - Pruning old uploaded records to keep DB lean
 */
@Dao
interface DeliveryAnalyticsDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertTelemetry(entity: DeliveryAnalyticsEntity)

    /** Returns all records that have not yet been uploaded to the backend. */
    @Query("SELECT * FROM delivery_analytics WHERE isUploaded = 0 ORDER BY capturedAtMs ASC")
    suspend fun getPendingUploads(): List<DeliveryAnalyticsEntity>

    /** Returns all records for a specific order (for on-device summary screen). */
    @Query("SELECT * FROM delivery_analytics WHERE orderId = :orderId ORDER BY capturedAtMs ASC")
    suspend fun getByOrderId(orderId: Int): List<DeliveryAnalyticsEntity>

    /** Marks a set of records as uploaded after a successful batch sync. */
    @Query("UPDATE delivery_analytics SET isUploaded = 1 WHERE id IN (:ids)")
    suspend fun markUploaded(ids: List<Int>)

    /** Deletes uploaded records older than [cutoffMs] to keep the DB size small. */
    @Query("DELETE FROM delivery_analytics WHERE isUploaded = 1 AND capturedAtMs < :cutoffMs")
    suspend fun pruneUploaded(cutoffMs: Long)

    /** Total number of un-uploaded records (for diagnostic overlay). */
    @Query("SELECT COUNT(*) FROM delivery_analytics WHERE isUploaded = 0")
    suspend fun pendingCount(): Int
}
