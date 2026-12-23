package com.example.floatingflavors.app.feature.user.presentation.order

import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import com.example.floatingflavors.app.feature.user.data.order.dto.UserOrderDetailDto
import java.io.File
import java.io.FileOutputStream
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

data class InvoicePdfResult(
    val success: Boolean,
    val fileName: String? = null,
    val uri: Uri? = null,
    val error: String? = null
)

/**
 * Generates a clean, Flipkart-style A4 Tax Invoice PDF using Android's built-in PdfDocument API
 * and saves it directly into the device's Downloads folder via MediaStore (API 29+) or legacy
 * external Downloads directory (API 23-28).
 */
object InvoicePdfGenerator {

    private const val PAGE_WIDTH = 595   // A4 width in points (72 dpi)
    private const val PAGE_HEIGHT = 842  // A4 height in points (72 dpi)
    private const val MARGIN = 36f
    private const val CONTENT_WIDTH = PAGE_WIDTH - MARGIN * 2

    private val ORANGE = Color.parseColor("#FF6B00")
    private val DARK = Color.parseColor("#111827")
    private val MUTED = Color.parseColor("#6B7280")
    private val LIGHT_BG = Color.parseColor("#F8FAFC")
    private val BORDER = Color.parseColor("#E5E7EB")
    private val GREEN_BG = Color.parseColor("#ECFDF5")
    private val GREEN_TEXT = Color.parseColor("#047857")
    private val WHITE = Color.WHITE

    fun generateAndSave(
        context: Context,
        order: UserOrderDetailDto,
        formattedDate: String,
        paymentMethod: String? = null,
        transactionId: String? = null
    ): InvoicePdfResult {
        val doc = PdfDocument()
        return try {
            val pageInfo = PdfDocument.PageInfo.Builder(PAGE_WIDTH, PAGE_HEIGHT, 1).create()
            val page = doc.startPage(pageInfo)
            drawInvoice(page.canvas, order, formattedDate, paymentMethod, transactionId)
            doc.finishPage(page)

            val safeId = (order.id ?: "order").replace(Regex("[^A-Za-z0-9_-]"), "_")
            val timestamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.getDefault()).format(Date())
            val fileName = "FloatingFlavors_Invoice_${safeId}_$timestamp.pdf"

            val savedUri = saveToDownloads(context, doc, fileName)
            InvoicePdfResult(success = true, fileName = fileName, uri = savedUri)
        } catch (e: Exception) {
            InvoicePdfResult(success = false, error = e.message ?: "Failed to generate PDF")
        } finally {
            doc.close()
        }
    }

    fun openPdf(context: Context, uri: Uri) {
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, "application/pdf")
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        try {
            context.startActivity(Intent.createChooser(intent, "Open Invoice PDF"))
        } catch (_: Exception) {
            // No PDF viewer installed; file is still safely saved in Downloads.
        }
    }

    private fun saveToDownloads(context: Context, doc: PdfDocument, fileName: String): Uri {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val resolver = context.contentResolver
            val values = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, fileName)
                put(MediaStore.Downloads.MIME_TYPE, "application/pdf")
                put(MediaStore.Downloads.RELATIVE_PATH, "${Environment.DIRECTORY_DOWNLOADS}/FloatingFlavors")
                put(MediaStore.Downloads.IS_PENDING, 1)
            }
            val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                ?: throw IllegalStateException("Could not create Downloads entry")
            resolver.openOutputStream(uri)?.use { out ->
                doc.writeTo(out)
            } ?: throw IllegalStateException("Could not open output stream")
            values.clear()
            values.put(MediaStore.Downloads.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
            uri
        } else {
            @Suppress("DEPRECATION")
            val dir = File(
                Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                "FloatingFlavors"
            )
            if (!dir.exists()) dir.mkdirs()
            val file = File(dir, fileName)
            FileOutputStream(file).use { out -> doc.writeTo(out) }
            Uri.fromFile(file)
        }
    }

    private fun drawInvoice(
        canvas: Canvas,
        order: UserOrderDetailDto,
        formattedDate: String,
        paymentMethod: String?,
        transactionId: String?
    ) {
        val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            color = BORDER
            strokeWidth = 1f
        }
        val textPaint = Paint(Paint.ANTI_ALIAS_FLAG)

        // ---------- 1. TOP BRAND HEADER ----------
        fillPaint.color = DARK
        canvas.drawRect(0f, 0f, PAGE_WIDTH.toFloat(), 92f, fillPaint)

        // Orange accent bar under header
        fillPaint.color = ORANGE
        canvas.drawRect(0f, 92f, PAGE_WIDTH.toFloat(), 97f, fillPaint)

        textPaint.color = WHITE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 22f
        canvas.drawText("Floating Flavors", MARGIN, 44f, textPaint)

        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 10f
        textPaint.color = Color.parseColor("#D1D5DB")
        canvas.drawText("Cloud Kitchen & Catering Services  •  support@cloudkitchen.com", MARGIN, 64f, textPaint)

        // Right-aligned Tax Invoice badge
        val badgeRect = RectF(PAGE_WIDTH - MARGIN - 140f, 26f, PAGE_WIDTH - MARGIN, 70f)
        fillPaint.color = ORANGE
        canvas.drawRoundRect(badgeRect, 6f, 6f, fillPaint)

        textPaint.color = WHITE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 12f
        textPaint.textAlign = Paint.Align.CENTER
        canvas.drawText("TAX INVOICE", badgeRect.centerX(), badgeRect.centerY() - 2f, textPaint)
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 8.5f
        canvas.drawText("Original for Recipient", badgeRect.centerX(), badgeRect.centerY() + 11f, textPaint)
        textPaint.textAlign = Paint.Align.LEFT

        var y = 122f

        // ---------- 2. ORDER / INVOICE META STRIP ----------
        val metaRect = RectF(MARGIN, y, PAGE_WIDTH - MARGIN, y + 64f)
        fillPaint.color = LIGHT_BG
        canvas.drawRoundRect(metaRect, 6f, 6f, fillPaint)
        canvas.drawRoundRect(metaRect, 6f, 6f, strokePaint)

        val colW = CONTENT_WIDTH / 4f
        val orderIdText = "#${order.id ?: "-"}"
        val invoiceNo = "FF-INV-${order.id ?: "000"}"
        val statusText = (order.status ?: "PENDING").replace("_", " ").uppercase(Locale.getDefault())

        drawMetaCell(canvas, textPaint, "ORDER ID", orderIdText, MARGIN + 12f, y + 24f)
        drawMetaCell(canvas, textPaint, "INVOICE NO.", invoiceNo, MARGIN + colW + 8f, y + 24f)
        drawMetaCell(canvas, textPaint, "ORDER DATE", formattedDate, MARGIN + colW * 2 + 8f, y + 24f)
        drawMetaCell(canvas, textPaint, "ORDER STATUS", statusText, MARGIN + colW * 3 + 8f, y + 24f)

        y += 84f

        // ---------- 3. SOLD BY & SHIP TO (2-COLUMN FLIPKART STYLE) ----------
        val halfW = (CONTENT_WIDTH - 14f) / 2f
        val addrBoxH = 104f

        // Left: Sold By
        val leftRect = RectF(MARGIN, y, MARGIN + halfW, y + addrBoxH)
        fillPaint.color = WHITE
        canvas.drawRoundRect(leftRect, 6f, 6f, fillPaint)
        canvas.drawRoundRect(leftRect, 6f, 6f, strokePaint)

        textPaint.color = ORANGE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9.5f
        canvas.drawText("SOLD BY / KITCHEN", leftRect.left + 12f, y + 20f, textPaint)

        textPaint.color = DARK
        textPaint.textSize = 11f
        canvas.drawText("Floating Flavors Cloud Kitchen", leftRect.left + 12f, y + 38f, textPaint)

        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 9.5f
        canvas.drawText("Chennai, Tamil Nadu, India", leftRect.left + 12f, y + 54f, textPaint)
        canvas.drawText("Email: support@cloudkitchen.com", leftRect.left + 12f, y + 68f, textPaint)
        canvas.drawText("GSTIN: 33AABCF0000F1Z5 (Demo)", leftRect.left + 12f, y + 84f, textPaint)

        // Right: Billing & Shipping Address
        val rightRect = RectF(MARGIN + halfW + 14f, y, PAGE_WIDTH - MARGIN, y + addrBoxH)
        fillPaint.color = WHITE
        canvas.drawRoundRect(rightRect, 6f, 6f, fillPaint)
        canvas.drawRoundRect(rightRect, 6f, 6f, strokePaint)

        textPaint.color = ORANGE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9.5f
        canvas.drawText("BILLING & SHIPPING ADDRESS", rightRect.left + 12f, y + 20f, textPaint)

        textPaint.color = DARK
        textPaint.textSize = 11f
        canvas.drawText(order.customer_name?.takeIf { it.isNotBlank() } ?: "Valued Customer", rightRect.left + 12f, y + 38f, textPaint)

        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 9.5f
        val addrLines = wrapText(
            order.delivery_address?.takeIf { it.isNotBlank() } ?: "Address unavailable",
            textPaint,
            halfW - 24f
        )
        var addrY = y + 54f
        addrLines.take(3).forEach { line ->
            canvas.drawText(line, rightRect.left + 12f, addrY, textPaint)
            addrY += 14f
        }

        y += addrBoxH + 16f

        // ---------- 4. PAYMENT INFO (ONLY IF AVAILABLE) ----------
        val effectiveMethod = paymentMethod?.takeIf { it.isNotBlank() } ?: order.payment_method?.takeIf { it.isNotBlank() }
        val effectiveTxn = transactionId?.takeIf { it.isNotBlank() } ?: order.txn_id?.takeIf { it.isNotBlank() }
        if (effectiveMethod != null || effectiveTxn != null) {
            val payRect = RectF(MARGIN, y, PAGE_WIDTH - MARGIN, y + 40f)
            fillPaint.color = GREEN_BG
            canvas.drawRoundRect(payRect, 6f, 6f, fillPaint)

            textPaint.color = GREEN_TEXT
            textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
            textPaint.textSize = 9.5f
            val parts = buildList {
                if (effectiveMethod != null) add("Payment Mode: ${effectiveMethod.uppercase(Locale.getDefault())}")
                if (effectiveTxn != null) add("Transaction ID: $effectiveTxn")
            }
            canvas.drawText(parts.joinToString("     |     "), payRect.left + 12f, y + 24f, textPaint)
            y += 56f
        }

        // ---------- 5. ITEMIZED PRODUCT TABLE ----------
        textPaint.color = DARK
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 11f
        canvas.drawText("Order Items Summary", MARGIN, y + 4f, textPaint)
        y += 14f

        val colSno = MARGIN + 8f
        val colName = MARGIN + 46f
        val colQty = PAGE_WIDTH - MARGIN - 150f
        val colAmt = PAGE_WIDTH - MARGIN - 12f

        // Table Header
        val headerRect = RectF(MARGIN, y, PAGE_WIDTH - MARGIN, y + 28f)
        fillPaint.color = DARK
        canvas.drawRect(headerRect, fillPaint)

        textPaint.color = WHITE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9.5f
        canvas.drawText("S.No", colSno, y + 18f, textPaint)
        canvas.drawText("Product / Dish Description", colName, y + 18f, textPaint)
        textPaint.textAlign = Paint.Align.CENTER
        canvas.drawText("Qty", colQty, y + 18f, textPaint)
        textPaint.textAlign = Paint.Align.RIGHT
        canvas.drawText("Amount (₹)", colAmt, y + 18f, textPaint)
        textPaint.textAlign = Paint.Align.LEFT
        y += 28f

        val items = order.items.orEmpty()
        val grandTotal = order.amount?.toDoubleOrNull() ?: 0.0
        val totalQty = items.sumOf { (it.qty ?: 0).coerceAtLeast(0) }

        if (items.isEmpty()) {
            val rowRect = RectF(MARGIN, y, PAGE_WIDTH - MARGIN, y + 32f)
            fillPaint.color = WHITE
            canvas.drawRect(rowRect, fillPaint)
            canvas.drawRect(rowRect, strokePaint)
            textPaint.color = MUTED
            textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
            textPaint.textSize = 10f
            canvas.drawText("No line items returned by server", colName, y + 20f, textPaint)
            y += 32f
        } else {
            items.forEachIndexed { index, item ->
                val rowH = 30f
                val rowRect = RectF(MARGIN, y, PAGE_WIDTH - MARGIN, y + rowH)
                fillPaint.color = if (index % 2 == 0) WHITE else LIGHT_BG
                canvas.drawRect(rowRect, fillPaint)
                canvas.drawRect(rowRect, strokePaint)

                textPaint.color = DARK
                textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
                textPaint.textSize = 10f
                canvas.drawText("${index + 1}", colSno + 6f, y + 19f, textPaint)

                textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
                canvas.drawText(item.name?.takeIf { it.isNotBlank() } ?: "Menu Item", colName, y + 19f, textPaint)

                textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
                textPaint.textAlign = Paint.Align.CENTER
                canvas.drawText("${item.qty ?: 0}", colQty, y + 19f, textPaint)

                textPaint.textAlign = Paint.Align.RIGHT
                val lineLabel = if (items.size == 1) {
                    String.format(Locale.getDefault(), "₹%.2f", grandTotal)
                } else {
                    "Included"
                }
                canvas.drawText(lineLabel, colAmt, y + 19f, textPaint)
                textPaint.textAlign = Paint.Align.LEFT

                y += rowH
            }
        }

        // Total Summary Row
        y += 12f
        val totalBoxW = 240f
        val totalBoxRect = RectF(PAGE_WIDTH - MARGIN - totalBoxW, y, PAGE_WIDTH - MARGIN, y + 74f)
        fillPaint.color = LIGHT_BG
        canvas.drawRoundRect(totalBoxRect, 6f, 6f, fillPaint)
        canvas.drawRoundRect(totalBoxRect, 6f, 6f, strokePaint)

        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 9.5f
        canvas.drawText("Total Quantity", totalBoxRect.left + 12f, y + 20f, textPaint)
        textPaint.textAlign = Paint.Align.RIGHT
        canvas.drawText("$totalQty item(s)", totalBoxRect.right - 12f, y + 20f, textPaint)

        strokePaint.color = BORDER
        canvas.drawLine(totalBoxRect.left + 12f, y + 32f, totalBoxRect.right - 12f, y + 32f, strokePaint)

        textPaint.textAlign = Paint.Align.LEFT
        textPaint.color = DARK
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 13f
        canvas.drawText("GRAND TOTAL", totalBoxRect.left + 12f, y + 54f, textPaint)

        textPaint.color = ORANGE
        textPaint.textAlign = Paint.Align.RIGHT
        textPaint.textSize = 15f
        canvas.drawText(String.format(Locale.getDefault(), "₹%.2f", grandTotal), totalBoxRect.right - 12f, y + 54f, textPaint)
        textPaint.textAlign = Paint.Align.LEFT

        // Amount in words on the left side
        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9f
        canvas.drawText("AMOUNT IN WORDS", MARGIN, y + 18f, textPaint)
        textPaint.color = DARK
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 9.5f
        val words = "Rupees ${numberToWords(grandTotal.toLong())} Only"
        val wordLines = wrapText(words, textPaint, CONTENT_WIDTH - totalBoxW - 24f)
        var wy = y + 34f
        wordLines.take(3).forEach { line ->
            canvas.drawText(line, MARGIN, wy, textPaint)
            wy += 13f
        }

        // ---------- 6. DECLARATION & AUTHORIZED SIGNATORY ----------
        val footerTop = PAGE_HEIGHT - 128f
        strokePaint.color = BORDER
        canvas.drawLine(MARGIN, footerTop, PAGE_WIDTH - MARGIN, footerTop, strokePaint)

        textPaint.color = DARK
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9.5f
        canvas.drawText("Declaration", MARGIN, footerTop + 18f, textPaint)

        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 8.5f
        canvas.drawText(
            "This is a computer-generated invoice issued by Floating Flavors.",
            MARGIN,
            footerTop + 33f,
            textPaint
        )
        canvas.drawText(
            "No physical signature is required. All amounts are in INR (₹).",
            MARGIN,
            footerTop + 46f,
            textPaint
        )

        textPaint.textAlign = Paint.Align.RIGHT
        textPaint.color = DARK
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        textPaint.textSize = 9.5f
        canvas.drawText("For Floating Flavors", PAGE_WIDTH - MARGIN, footerTop + 18f, textPaint)
        textPaint.color = ORANGE
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.ITALIC)
        textPaint.textSize = 13f
        canvas.drawText("Authorized Signatory", PAGE_WIDTH - MARGIN, footerTop + 42f, textPaint)
        textPaint.textAlign = Paint.Align.LEFT

        // Bottom thank-you band
        fillPaint.color = LIGHT_BG
        canvas.drawRect(0f, PAGE_HEIGHT - 44f, PAGE_WIDTH.toFloat(), PAGE_HEIGHT.toFloat(), fillPaint)
        textPaint.color = MUTED
        textPaint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.NORMAL)
        textPaint.textSize = 9f
        textPaint.textAlign = Paint.Align.CENTER
        canvas.drawText(
            "Thank you for ordering with Floating Flavors!  •  For support: support@cloudkitchen.com",
            PAGE_WIDTH / 2f,
            PAGE_HEIGHT - 19f,
            textPaint
        )
        textPaint.textAlign = Paint.Align.LEFT
    }

    private fun drawMetaCell(
        canvas: Canvas,
        paint: Paint,
        label: String,
        value: String,
        x: Float,
        y: Float
    ) {
        paint.color = MUTED
        paint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        paint.textSize = 8f
        canvas.drawText(label, x, y, paint)

        paint.color = DARK
        paint.typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
        paint.textSize = 10f
        canvas.drawText(value, x, y + 18f, paint)
    }

    private fun wrapText(text: String, paint: Paint, maxWidth: Float): List<String> {
        val words = text.split(Regex("\\s+"))
        val lines = mutableListOf<String>()
        var current = StringBuilder()
        for (word in words) {
            val candidate = if (current.isEmpty()) word else "$current $word"
            if (paint.measureText(candidate) <= maxWidth) {
                current = StringBuilder(candidate)
            } else {
                if (current.isNotEmpty()) lines.add(current.toString())
                current = StringBuilder(word)
            }
        }
        if (current.isNotEmpty()) lines.add(current.toString())
        return lines
    }

    private fun numberToWords(number: Long): String {
        if (number == 0L) return "Zero"
        val units = arrayOf(
            "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
            "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
            "Seventeen", "Eighteen", "Nineteen"
        )
        val tens = arrayOf(
            "", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"
        )
        fun convert(n: Long): String = when {
            n < 20 -> units[n.toInt()]
            n < 100 -> tens[(n / 10).toInt()] + if (n % 10 != 0L) " ${units[(n % 10).toInt()]}" else ""
            n < 1000 -> "${units[(n / 100).toInt()]} Hundred" + if (n % 100 != 0L) " ${convert(n % 100)}" else ""
            n < 100_000 -> "${convert(n / 1000)} Thousand" + if (n % 1000 != 0L) " ${convert(n % 1000)}" else ""
            n < 10_000_000 -> "${convert(n / 100_000)} Lakh" + if (n % 100_000 != 0L) " ${convert(n % 100_000)}" else ""
            else -> "${convert(n / 10_000_000)} Crore" + if (n % 10_000_000 != 0L) " ${convert(n % 10_000_000)}" else ""
        }
        return convert(number.coerceAtLeast(0L))
    }
}
