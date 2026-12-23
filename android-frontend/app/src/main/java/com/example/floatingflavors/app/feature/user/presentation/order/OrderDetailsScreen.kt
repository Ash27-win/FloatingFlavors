package com.example.floatingflavors.app.feature.user.presentation.order

import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.outlined.Download
import androidx.compose.material.icons.outlined.LocationOn
import androidx.compose.material.icons.outlined.Phone
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.floatingflavors.app.core.util.BookingPaymentCache
import java.text.SimpleDateFormat
import java.util.*

@Composable
fun OrderDetailsScreen(
    orderId: String,
    viewModel: OrderDetailsViewModel,
    onBack: () -> Unit,
    onTrack: () -> Unit
) {
    LaunchedEffect(orderId) {
        viewModel.load(orderId)
    }

    val context = LocalContext.current
    val uiState by viewModel.state.collectAsState()
    val order = (uiState as? OrderDetailsUiState.Success)?.order
    val cachedPayment = remember(order?.id) { BookingPaymentCache.get(context, order?.id) }
    val displayPaymentMethod = order?.payment_method?.takeIf { it.isNotBlank() } ?: cachedPayment?.method?.takeIf { it.isNotBlank() }
    val displayTxnId = order?.txn_id?.takeIf { it.isNotBlank() } ?: cachedPayment?.txnId?.takeIf { it.isNotBlank() }

    val subtotal = order?.amount?.toDoubleOrNull() ?: 0.0

    val formattedDate = remember(order?.created_at) {
        try {
            val input = SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())
            val output = SimpleDateFormat("MMM dd, yyyy", Locale.getDefault())
            output.format(input.parse(order?.created_at?.substring(0, 10) ?: "")!!)
        } catch (e: Exception) {
            order?.created_at ?: "-"
        }
    }

    when (val state = uiState) {

        /* ---------------- LOADING ---------------- */
        is OrderDetailsUiState.Loading -> {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xFFF8FAFC)),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Spacer(Modifier.height(48.dp))
                CircularProgressIndicator(color = Color(0xFFFF6B00))
                Spacer(Modifier.height(12.dp))
                Text("Loading order details...", color = Color(0xFF6B7280))
            }
        }

        /* ---------------- ERROR (404 / 401 / 500 / network ...) ---------------- */
        is OrderDetailsUiState.Error -> {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xFFF8FAFC))
                    .padding(24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Spacer(Modifier.height(48.dp))
                Text(
                    "⚠️",
                    fontSize = 40.sp
                )
                Spacer(Modifier.height(12.dp))
                Text(
                    state.message,
                    color = Color(0xFF6B7280),
                    textAlign = androidx.compose.ui.text.style.TextAlign.Center
                )
                Spacer(Modifier.height(20.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    OutlinedButton(onClick = onBack) { Text("Back") }
                    Button(
                        onClick = { viewModel.retry() },
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFF6B00))
                    ) { Text("Retry") }
                }
            }
        }

        /* ---------------- SUCCESS ---------------- */
        is OrderDetailsUiState.Success -> Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF8FAFC))
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) {

        /* ---------------- HEADER ---------------- */
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                Icons.Default.ArrowBack,
                contentDescription = null,
                modifier = Modifier.clickable { onBack() }
            )
            Spacer(Modifier.width(12.dp))
            Text(
                "Order Invoice",
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold
            )
        }

        Spacer(Modifier.height(16.dp))

        /* ---------------- ORDER SUMMARY ---------------- */
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            colors = CardDefaults.cardColors(Color.White)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                // 🔹 ORDER ID + DATE (LEFT)
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        "Order #${order?.id ?: "-"}",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF111827)
                    )
                    Spacer(Modifier.height(4.dp))
                    Text(
                        formattedDate,
                        fontSize = 13.sp,
                        color = Color(0xFF6B7280)
                    )
                }

                Spacer(Modifier.width(12.dp))

                // 🔹 STATUS CHIP (RIGHT - NO OVERLAP)
                OrderStatusChip(
                    status = order?.status ?: "Pending",
                    isEvent = false
                )
            }
        }

        Spacer(Modifier.height(16.dp))

        /* ---------------- REJECTION NOTICE (real backend data) ---------------- */
        val rejectedStatus = order?.status?.lowercase() in setOf("rejected", "cancelled")
        if (rejectedStatus) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(Color(0xFFFDECEA))
            ) {
                Column(Modifier.padding(16.dp)) {
                    Text(
                        if (order?.status?.equals("CANCELLED", true) == true) "Order Cancelled" else "Order Rejected",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFFC62828)
                    )
                    Spacer(Modifier.height(4.dp))
                    Text(
                        order?.reject_reason?.takeIf { it.isNotBlank() }
                            ?: "No reason provided by the kitchen.",
                        fontSize = 13.sp,
                        color = Color(0xFF7F1D1D)
                    )
                }
            }
            Spacer(Modifier.height(16.dp))
        }

        /* ---------------- ORDER DETAILS ---------------- */
        Card(
            shape = RoundedCornerShape(16.dp),
            colors = CardDefaults.cardColors(Color.White)
        ) {
            Column(Modifier.padding(16.dp)) {

                Text("Order Details", fontWeight = FontWeight.Bold)

                Spacer(Modifier.height(12.dp))

                // Backend stores only name + qty per item (order_items table).
                // No per-item price exists, so none is displayed.
                order?.items.orEmpty().forEach {
                    Row(
                        Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(it.name ?: "-", fontWeight = FontWeight.Medium)
                        Text(
                            "× ${it.qty ?: 0}",
                            fontWeight = FontWeight.Medium,
                            color = Color(0xFF6B7280)
                        )
                    }
                    Spacer(Modifier.height(8.dp))
                }

                Divider(Modifier.padding(vertical = 12.dp))

                // Backend truth: `amount` is the amount actually charged for this order.
                // Delivery fee / GST / discounts are not stored per order, so they are not shown.
                PriceRow("Total Amount", subtotal, true)
            }
        }

        Spacer(Modifier.height(16.dp))

        /* ---------- DELIVERY INFO ---------- */
        Card(
            shape = RoundedCornerShape(18.dp),
            colors = CardDefaults.cardColors(Color.White)
        ) {
            Column(Modifier.padding(16.dp)) {

                Text("Delivery Information", fontWeight = FontWeight.Bold)

                Spacer(Modifier.height(10.dp))

                // 📍 Delivery Address
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Outlined.LocationOn,
                        contentDescription = null,
                        tint = Color(0xFF6B7280),
                        modifier = Modifier.size(18.dp)
                    )
                    Spacer(Modifier.width(8.dp))
                    Text("Delivery Address", fontWeight = FontWeight.Medium)
                }

                Spacer(Modifier.height(4.dp))

                Text(
                    order?.delivery_address ?: "Address unavailable",
                    color = Color(0xFF6B7280),
                    modifier = Modifier.padding(start = 26.dp)
                )

                Spacer(Modifier.height(12.dp))

                // 📞 Contact Number
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Outlined.Phone,
                        contentDescription = null,
                        tint = Color(0xFF6B7280),
                        modifier = Modifier.size(18.dp)
                    )
                    Spacer(Modifier.width(8.dp))
                    Text("Contact Number", fontWeight = FontWeight.Medium)
                }

                Spacer(Modifier.height(4.dp))

                Text(
                    "Available in profile",
                    color = Color(0xFF6B7280),
                    modifier = Modifier.padding(start = 26.dp)
                )
            }
        }


        /* ---------------- PAYMENT INFO (Shown when returned by backend or cached from checkout) ---------------- */
        if (displayPaymentMethod != null || displayTxnId != null) {
            Spacer(Modifier.height(16.dp))
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(Color.White)
            ) {
                Column(Modifier.padding(16.dp)) {
                    Text("Payment Details", fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(10.dp))
                    if (displayPaymentMethod != null) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text("Payment Method", color = Color(0xFF6B7280), fontSize = 13.sp)
                            Text(
                                displayPaymentMethod.uppercase(Locale.getDefault()),
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 13.sp,
                                color = Color(0xFF111827)
                            )
                        }
                    }
                    if (displayTxnId != null) {
                        Spacer(Modifier.height(6.dp))
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text("Transaction ID", color = Color(0xFF6B7280), fontSize = 13.sp)
                            Spacer(Modifier.width(12.dp))
                            Text(
                                displayTxnId,
                                fontWeight = FontWeight.Medium,
                                fontSize = 12.sp,
                                color = Color(0xFF047857),
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    }
                }
            }
        }

        Spacer(Modifier.height(16.dp))

        /* ---------------- ACTION BUTTONS ---------------- */
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            OutlinedButton(
                modifier = Modifier
                    .weight(1f)
                    .height(48.dp),
                shape = RoundedCornerShape(24.dp),
                contentPadding = PaddingValues(horizontal = 12.dp),
                onClick = {
                    val currentOrder = order ?: return@OutlinedButton
                    val result = InvoicePdfGenerator.generateAndSave(
                        context = context,
                        order = currentOrder,
                        formattedDate = formattedDate,
                        paymentMethod = displayPaymentMethod,
                        transactionId = displayTxnId
                    )
                    if (result.success) {
                        Toast.makeText(
                            context,
                            "Invoice saved to Downloads/FloatingFlavors/${result.fileName}",
                            Toast.LENGTH_LONG
                        ).show()
                        result.uri?.let { InvoicePdfGenerator.openPdf(context, it) }
                    } else {
                        Toast.makeText(
                            context,
                            result.error ?: "Failed to download invoice",
                            Toast.LENGTH_SHORT
                        ).show()
                    }
                }
            ) {
                Icon(
                    imageVector = Icons.Outlined.Download,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp)
                )
                Spacer(Modifier.width(6.dp))
                Text(
                    "Download PDF",
                    maxLines = 1,
                    softWrap = false,
                    overflow = TextOverflow.Ellipsis
                )
            }

            if (!orderId.startsWith("CAT", ignoreCase = true)) {
                Button(
                    modifier = Modifier
                        .weight(1f)
                        .height(48.dp),
                    shape = RoundedCornerShape(24.dp),
                    onClick = onTrack,
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Color(0xFFFF6B00)
                    )
                ) {
                    Text(
                        "Track",
                        maxLines = 1,
                        softWrap = false
                    )
                }
            }
        }

        Spacer(Modifier.height(16.dp))

        /* ---------------- SUPPORT ---------------- */
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(14.dp),
            colors = CardDefaults.cardColors(Color(0xFFEFF6FF))
        ) {
            Text(
                modifier = Modifier.padding(16.dp),
                text = "Need help? Contact our support team at\nsupport@cloudkitchen.com",
                fontSize = 13.sp,
                color = Color(0xFF2563EB)
            )
        }
    }
    } // end when(uiState)
}

@Composable
private fun PriceRow(label: String, value: Double, bold: Boolean = false) {
    Row(Modifier.fillMaxWidth(), Arrangement.SpaceBetween) {
        Text(label, color = Color(0xFF6B7280))
        Text(
            "₹${String.format("%.2f", value)}",
            fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal
        )
    }
}
