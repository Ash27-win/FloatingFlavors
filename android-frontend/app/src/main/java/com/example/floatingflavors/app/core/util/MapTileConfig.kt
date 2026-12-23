package com.example.floatingflavors.app.core.util

import android.content.Context
import android.util.Log
import org.osmdroid.config.Configuration
import org.osmdroid.tileprovider.tilesource.OnlineTileSourceBase
import org.osmdroid.util.MapTileIndex
import org.osmdroid.views.MapView
import org.osmdroid.views.overlay.CopyrightOverlay
import java.io.File

/**
 * Centralized osmdroid configuration for both User Order Tracking and Delivery Tracking maps.
 *
 * Uses Esri World Street Map (HTTPS, no API key required, no OSM 403 block, no CARTO watermark)
 * with a single unified tile cache and proper attribution overlay.
 */
object MapTileConfig {

    private const val TAG = "MapTileConfig"
    private const val PREFS_NAME = "osm"
    private const val KEY_CACHE_CLEARED = "osm_tile_cache_cleared_v3"

    @Volatile
    private var isConfigured = false

    val ESRI_WORLD_STREET_MAP: OnlineTileSourceBase = object : OnlineTileSourceBase(
        "EsriWorldStreetMap",
        0,
        19,
        256,
        ".png",
        arrayOf("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/"),
        "Tiles © Esri — Esri, HERE, Garmin, OpenStreetMap contributors"
    ) {
        override fun getTileURLString(pMapTileIndex: Long): String {
            return "$baseUrl${MapTileIndex.getZoom(pMapTileIndex)}/" +
                "${MapTileIndex.getY(pMapTileIndex)}/" +
                "${MapTileIndex.getX(pMapTileIndex)}"
        }
    }

    fun configure(context: Context) {
        if (isConfigured) return
        synchronized(this) {
            if (isConfigured) return
            val appCtx = context.applicationContext
            val prefs = appCtx.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val config = Configuration.getInstance()
            config.load(appCtx, prefs)

            config.userAgentValue = "${appCtx.packageName}/1.0 (Android; support@floatingflavors.com)"
            config.tileDownloadThreads = 2.toShort()
            config.tileFileSystemThreads = 2.toShort()
            config.expirationExtendedDuration = 7L * 24 * 60 * 60 * 1000 // 7 days cache

            val baseDir = File(appCtx.cacheDir, "osmdroid_tiles")
            if (!baseDir.exists()) baseDir.mkdirs()
            config.osmdroidBasePath = baseDir
            config.osmdroidTileCache = baseDir

            // One-time cleanup of previously cached 403 / CARTO API-key tiles
            if (!prefs.getBoolean(KEY_CACHE_CLEARED, false)) {
                runCatching {
                    File(appCtx.cacheDir, "osmdroid").deleteRecursively()
                    baseDir.listFiles()?.forEach { it.deleteRecursively() }
                    baseDir.mkdirs()
                }.onSuccess {
                    prefs.edit().putBoolean(KEY_CACHE_CLEARED, true).apply()
                    Log.i(TAG, "Cleared stale osmdroid 403 / CARTO tile cache (v3).")
                }.onFailure {
                    Log.w(TAG, "Failed to clear stale osmdroid tile cache: ${it.message}")
                }
            }

            isConfigured = true
        }
    }

    fun applyTo(mapView: MapView) {
        mapView.setTileSource(ESRI_WORLD_STREET_MAP)
        mapView.setUseDataConnection(true)
        mapView.setMultiTouchControls(true)
        mapView.isTilesScaledToDpi = true
        mapView.isHorizontalMapRepetitionEnabled = false
        mapView.isVerticalMapRepetitionEnabled = false

        val hasCopyright = mapView.overlays.any { it is CopyrightOverlay }
        if (!hasCopyright) {
            mapView.overlays.add(CopyrightOverlay(mapView.context))
        }
    }
}
