package com.example.floatingflavors.app.feature.delivery.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query

@Dao
interface RouteCacheDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveRoute(route: RouteCacheEntity)

    @Query("SELECT * FROM route_cache WHERE orderId = :orderId")
    suspend fun getRoute(orderId: Int): RouteCacheEntity?

    @Query("DELETE FROM route_cache WHERE orderId = :orderId")
    suspend fun clearRoute(orderId: Int)
}
