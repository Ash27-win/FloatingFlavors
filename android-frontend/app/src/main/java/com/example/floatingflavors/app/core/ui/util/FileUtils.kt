package com.example.floatingflavors.app.core.ui.util

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import java.io.File
import java.io.InputStream

/**
 * Convert a content Uri (gallery/camera) into a compressed temporary JPEG File stored in cacheDir.
 * Resizes large images (max 1024px) so uploads stay well below PHP's 2MB upload_max_filesize.
 */
fun uriToFile(context: Context, uri: Uri, destFileName: String): File {
    val tempFile = File(context.cacheDir, destFileName)

    val bitmap = context.contentResolver.openInputStream(uri)?.use { input ->
        BitmapFactory.decodeStream(input)
    }

    if (bitmap != null) {
        val maxDim = 1024
        val scaled = if (bitmap.width > maxDim || bitmap.height > maxDim) {
            val ratio = minOf(maxDim.toFloat() / bitmap.width, maxDim.toFloat() / bitmap.height)
            val newW = (bitmap.width * ratio).toInt().coerceAtLeast(1)
            val newH = (bitmap.height * ratio).toInt().coerceAtLeast(1)
            Bitmap.createScaledBitmap(bitmap, newW, newH, true).also {
                if (it !== bitmap) bitmap.recycle()
            }
        } else {
            bitmap
        }
        tempFile.outputStream().use { out ->
            scaled.compress(Bitmap.CompressFormat.JPEG, 80, out)
        }
        scaled.recycle()
        return tempFile
    }

    val input: InputStream = context.contentResolver.openInputStream(uri)
        ?: throw IllegalArgumentException("Cannot open URI")
    tempFile.outputStream().use { out ->
        input.copyTo(out)
    }
    input.close()
    return tempFile
}