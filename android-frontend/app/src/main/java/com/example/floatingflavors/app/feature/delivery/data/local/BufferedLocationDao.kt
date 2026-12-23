package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query

@Dao
interface BufferedLocationDao {

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertLocation(location: BufferedLocationEntity)

    @Query("SELECT * FROM buffered_locations ORDER BY timestamp ASC LIMIT 50")
    suspend fun getPendingLocations(): List<BufferedLocationEntity>

    @Query("DELETE FROM buffered_locations WHERE id IN (:ids)")
    suspend fun deleteLocations(ids: List<Int>)
    
    @Query("DELETE FROM buffered_locations")
    suspend fun clearAll()
}
