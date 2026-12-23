package com.example.floatingflavors.app.feature.menu.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.RateReview
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material.icons.filled.Restaurant
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.outlined.StarOutline
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import coil.request.ImageRequest
import com.example.floatingflavors.app.core.network.NetworkClient
import com.example.floatingflavors.app.feature.menu.data.remote.dto.MenuItemDto

/**
 * Shared Food Details Bottom Sheet used by both User and Admin modules.
 * - User mode: view-only details + ADD / quantity stepper wired to Cart.
 * - Admin mode: view details + inline edit (description, name, price, category, stock, availability) + full edit navigation.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FoodDetailsBottomSheet(
    item: MenuItemDto,
    isAdmin: Boolean,
    onDismiss: () -> Unit,
    // User cart callbacks
    cartQuantity: Int = 0,
    onAddToCart: () -> Unit = {},
    onIncreaseCart: () -> Unit = {},
    onDecreaseCart: () -> Unit = {},
    // Admin edit callbacks
    isSaving: Boolean = false,
    onAdminSave: (
        name: String,
        description: String,
        price: Double?,
        category: String,
        stock: Int,
        isAvailable: Int
    ) -> Unit = { _, _, _, _, _, _ -> },
    onAdminFullEdit: () -> Unit = {},
    // Dynamic Reviews state & callbacks
    reviewsState: FoodReviewsUiState = FoodReviewsUiState(),
    onFilterReviews: (String) -> Unit = {},
    onLoadMoreReviews: () -> Unit = {},
    onSubmitReview: (rating: Int, comment: String?, onDone: () -> Unit) -> Unit = { _, _, _ -> }
) {
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)
    val context = LocalContext.current

    val accentTeal = Color(0xFF00897B)
    val primaryGreen = Color(0xFF00A651)

    val resolvedImageUrl = remember(item.image_full, item.image_url) {
        val raw = item.image_full?.takeIf { it.isNotBlank() }
            ?: item.image_url?.trim()?.takeIf { it.isNotBlank() }
            ?: return@remember null
        if (raw.startsWith("http://", true) || raw.startsWith("https://", true)) {
            if (raw.contains("://localhost") || raw.contains("://127.0.0.1")) {
                val path = raw.substringAfter("://").substringAfter('/')
                NetworkClient.BASE_URL.trimEnd('/') + "/" + path
            } else {
                raw
            }
        } else {
            NetworkClient.BASE_URL.trimEnd('/') + "/" + raw.trimStart('/')
        }
    }

    val stockCount = item.stock?.toIntOrNull() ?: 0
    val isAvailable = (item.is_available?.toIntOrNull() ?: 1) == 1
    val isSoldOut = stockCount <= 0 || !isAvailable
    val priceDisplay = item.price?.toDoubleOrNull()?.let { "₹${it.toInt()}" } ?: "₹0"
    val effectiveRating = reviewsState.averageRating ?: item.rating
    val effectiveReviewCount = if (reviewsState.totalReviews > 0) reviewsState.totalReviews else (item.review_count ?: 0)

    // User write review state
    var showReviewForm by remember(item.id) { mutableStateOf(false) }
    var reviewRating by remember(item.id) { mutableStateOf(5) }
    var reviewComment by remember(item.id) { mutableStateOf("") }

    // Admin inline edit state
    var isEditing by remember(item.id) { mutableStateOf(false) }
    var editName by remember(item.id) { mutableStateOf(item.name ?: "") }
    var editCategory by remember(item.id) { mutableStateOf(item.category ?: "") }
    var editDescription by remember(item.id) { mutableStateOf(item.description ?: "") }
    var editPrice by remember(item.id) { mutableStateOf(item.price ?: "") }
    var editStock by remember(item.id) { mutableStateOf(item.stock ?: "0") }
    var editAvailable by remember(item.id) { mutableStateOf(isAvailable) }

    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = sheetState,
        containerColor = Color.White,
        shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp),
        dragHandle = { BottomSheetDefaults.DragHandle(color = Color(0xFFD1D5DB)) }
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .imePadding()
                .navigationBarsPadding()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp)
                .padding(bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            // 1. HERO IMAGE CARD
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(210.dp)
                    .clip(RoundedCornerShape(18.dp))
                    .background(Color(0xFFF3F4F6))
            ) {
                if (!resolvedImageUrl.isNullOrBlank()) {
                    AsyncImage(
                        model = ImageRequest.Builder(context)
                            .data(resolvedImageUrl)
                            .crossfade(true)
                            .build(),
                        contentDescription = item.name,
                        modifier = Modifier.fillMaxSize(),
                        contentScale = ContentScale.Crop
                    )
                } else {
                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Icon(
                            imageVector = Icons.Default.Restaurant,
                            contentDescription = null,
                            tint = Color(0xFF9CA3AF),
                            modifier = Modifier.size(48.dp)
                        )
                    }
                }

                // Top-left category badge
                Surface(
                    color = Color.White.copy(alpha = 0.92f),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier
                        .align(Alignment.TopStart)
                        .padding(12.dp)
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(5.dp)
                    ) {
                        Box(
                            modifier = Modifier
                                .size(8.dp)
                                .background(
                                    if (isAvailable) primaryGreen else Color.Red,
                                    CircleShape
                                )
                        )
                        Text(
                            text = item.category?.takeIf { it.isNotBlank() } ?: "Dish",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = Color(0xFF1F2937),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    }
                }

                // Top-right action buttons (Edit for Admin + Close)
                Row(
                    modifier = Modifier
                        .align(Alignment.TopEnd)
                        .padding(12.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    if (isAdmin) {
                        Surface(
                            shape = CircleShape,
                            color = Color.White.copy(alpha = 0.92f),
                            modifier = Modifier
                                .size(34.dp)
                                .clip(CircleShape)
                                .clickable { isEditing = !isEditing }
                        ) {
                            Box(contentAlignment = Alignment.Center) {
                                Icon(
                                    imageVector = Icons.Default.Edit,
                                    contentDescription = "Edit Details",
                                    tint = primaryGreen,
                                    modifier = Modifier.size(18.dp)
                                )
                            }
                        }
                    }

                    Surface(
                        shape = CircleShape,
                        color = Color.Black.copy(alpha = 0.72f),
                        modifier = Modifier
                            .size(34.dp)
                            .clip(CircleShape)
                            .clickable { onDismiss() }
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Icon(
                                imageVector = Icons.Default.Close,
                                contentDescription = "Close",
                                tint = Color.White,
                                modifier = Modifier.size(18.dp)
                            )
                        }
                    }
                }

                // Bottom-right Rating Pill
                effectiveRating?.let { ratingVal ->
                    Surface(
                        color = Color.Black.copy(alpha = 0.76f),
                        shape = RoundedCornerShape(10.dp),
                        modifier = Modifier
                            .align(Alignment.BottomEnd)
                            .padding(12.dp)
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Star,
                                contentDescription = null,
                                tint = Color(0xFFFFC107),
                                modifier = Modifier.size(14.dp)
                            )
                            Text(
                                text = "%.1f".format(ratingVal),
                                color = Color.White,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    }
                }
            }

            // 2. TITLE + PRICE ROW
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top
            ) {
                Column(modifier = Modifier.weight(1f).padding(end = 12.dp)) {
                    Text(
                        text = item.name ?: "Menu Item",
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF111827)
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = item.category?.takeIf { it.isNotBlank() } ?: "Floating Flavors Kitchen",
                        fontSize = 13.sp,
                        color = Color(0xFF6B7280)
                    )
                    Spacer(Modifier.height(6.dp))
                    Text(
                        text = item.description?.takeIf { it.isNotBlank() } ?: "No description available.",
                        fontSize = 14.sp,
                        color = Color(0xFF4B5563),
                        lineHeight = 20.sp
                    )
                }

                Text(
                    text = priceDisplay,
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    color = accentTeal
                )
            }

            // 3. RATING / STOCK STATUS & PRIMARY ACTION ROW
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Default.Star,
                            contentDescription = "Rating",
                            tint = Color(0xFFFFC107),
                            modifier = Modifier.size(16.dp)
                        )
                        Text(
                            text = buildString {
                                append(effectiveRating?.let { "%.1f".format(it) } ?: "No ratings yet")
                                if (effectiveReviewCount > 0) {
                                    append(" ($effectiveReviewCount ${if (effectiveReviewCount == 1) "review" else "reviews"})")
                                }
                            },
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = Color(0xFF111827)
                        )
                    }

                    val statusText = when {
                        !isAvailable -> "Unavailable"
                        stockCount <= 0 -> "Out of Stock"
                        stockCount <= 5 -> "Only $stockCount left"
                        else -> "In Stock ($stockCount)"
                    }
                    val statusBg = if (isSoldOut) Color(0xFFFEE2E2) else Color(0xFFDCFCE7)
                    val statusFg = if (isSoldOut) Color(0xFFDC2626) else Color(0xFF15803D)

                    Surface(
                        color = statusBg,
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Text(
                            text = statusText,
                            color = statusFg,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                        )
                    }
                }

                if (!isAdmin) {
                    // USER MODE: ADD or Quantity Stepper
                    when {
                        isSoldOut -> {
                            Surface(
                                color = Color(0xFFE5E7EB),
                                shape = RoundedCornerShape(50)
                            ) {
                                Text(
                                    text = "SOLD OUT",
                                    color = Color(0xFF6B7280),
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold,
                                    modifier = Modifier.padding(horizontal = 18.dp, vertical = 10.dp)
                                )
                            }
                        }
                        cartQuantity <= 0 -> {
                            Button(
                                onClick = onAddToCart,
                                shape = RoundedCornerShape(50),
                                colors = ButtonDefaults.buttonColors(containerColor = accentTeal),
                                contentPadding = PaddingValues(horizontal = 24.dp, vertical = 10.dp)
                            ) {
                                Text(
                                    text = "ADD",
                                    color = Color.White,
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 14.sp
                                )
                            }
                        }
                        else -> {
                            Row(
                                modifier = Modifier
                                    .background(accentTeal, RoundedCornerShape(50))
                                    .padding(horizontal = 6.dp, vertical = 4.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                IconButton(
                                    onClick = onDecreaseCart,
                                    modifier = Modifier.size(30.dp)
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.Remove,
                                        contentDescription = "Decrease",
                                        tint = Color.White,
                                        modifier = Modifier.size(16.dp)
                                    )
                                }
                                Text(
                                    text = cartQuantity.toString(),
                                    color = Color.White,
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 15.sp
                                )
                                IconButton(
                                    onClick = onIncreaseCart,
                                    modifier = Modifier.size(30.dp)
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.Add,
                                        contentDescription = "Increase",
                                        tint = Color.White,
                                        modifier = Modifier.size(16.dp)
                                    )
                                }
                            }
                        }
                    }
                } else {
                    // ADMIN MODE: Quick Edit toggle + Full Edit (for Image)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(
                            onClick = { isEditing = !isEditing },
                            shape = RoundedCornerShape(50),
                            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Edit,
                                contentDescription = null,
                                tint = primaryGreen,
                                modifier = Modifier.size(15.dp)
                            )
                            Spacer(Modifier.width(4.dp))
                            Text(
                                text = if (isEditing) "Close Edit" else "Quick Edit",
                                color = primaryGreen,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }

                        Button(
                            onClick = onAdminFullEdit,
                            shape = RoundedCornerShape(50),
                            colors = ButtonDefaults.buttonColors(containerColor = primaryGreen),
                            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp)
                        ) {
                            Text(
                                text = "Edit Image",
                                color = Color.White,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }
                }
            }

            // 4. ADMIN INLINE EDIT PANEL
            if (isAdmin && isEditing) {
                HorizontalDivider(color = Color(0xFFE5E7EB))
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color(0xFFF9FAFB), RoundedCornerShape(14.dp))
                        .border(1.dp, Color(0xFFE5E7EB), RoundedCornerShape(14.dp))
                        .padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Text(
                        text = "Edit Item Details",
                        fontSize = 15.sp,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF111827)
                    )

                    OutlinedTextField(
                        value = editName,
                        onValueChange = { editName = it },
                        label = { Text("Name") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )

                    OutlinedTextField(
                        value = editCategory,
                        onValueChange = { editCategory = it },
                        label = { Text("Category") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )

                    OutlinedTextField(
                        value = editDescription,
                        onValueChange = { editDescription = it },
                        label = { Text("Description") },
                        minLines = 2,
                        maxLines = 4,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        OutlinedTextField(
                            value = editPrice,
                            onValueChange = { s -> editPrice = s.filter { ch -> ch.isDigit() || ch == '.' } },
                            label = { Text("Price (₹)") },
                            singleLine = true,
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                            modifier = Modifier.weight(1f)
                        )
                        OutlinedTextField(
                            value = editStock,
                            onValueChange = { s -> editStock = s.filter { ch -> ch.isDigit() } },
                            label = { Text("Stock") },
                            singleLine = true,
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                            modifier = Modifier.weight(1f)
                        )
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text("Available", fontWeight = FontWeight.Medium, fontSize = 14.sp)
                        Switch(
                            checked = editAvailable,
                            onCheckedChange = { editAvailable = it },
                            colors = SwitchDefaults.colors(checkedTrackColor = primaryGreen)
                        )
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        OutlinedButton(
                            onClick = { isEditing = false },
                            enabled = !isSaving,
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(10.dp)
                        ) {
                            Text("Cancel")
                        }
                        Button(
                            onClick = {
                                onAdminSave(
                                    editName.trim(),
                                    editDescription.trim(),
                                    editPrice.toDoubleOrNull(),
                                    editCategory.trim(),
                                    editStock.toIntOrNull() ?: 0,
                                    if (editAvailable) 1 else 0
                                )
                            },
                            enabled = !isSaving && editName.isNotBlank(),
                            modifier = Modifier.weight(1f),
                            colors = ButtonDefaults.buttonColors(containerColor = primaryGreen),
                            shape = RoundedCornerShape(10.dp)
                        ) {
                            if (isSaving) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(16.dp),
                                    color = Color.White,
                                    strokeWidth = 2.dp
                                )
                            } else {
                                Text("Save", color = Color.White, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }
            }

            HorizontalDivider(color = Color(0xFFE5E7EB))

            // 5. CUSTOMER REVIEWS SECTION
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "Customer Reviews",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold,
                            color = Color(0xFF111827)
                        )
                        Surface(
                            color = Color(0xFFE0F2F1),
                            shape = CircleShape
                        ) {
                            Text(
                                text = effectiveReviewCount.toString(),
                                color = accentTeal,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp)
                            )
                        }
                    }

                    if (!isAdmin) {
                        TextButton(
                            onClick = { showReviewForm = !showReviewForm },
                            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.RateReview,
                                contentDescription = null,
                                tint = accentTeal,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(Modifier.width(4.dp))
                            Text(
                                text = if (showReviewForm) "Close" else "Write Review",
                                color = accentTeal,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }
                }

                // User Write Review Form
                if (!isAdmin && showReviewForm) {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(Color(0xFFF9FAFB), RoundedCornerShape(14.dp))
                            .border(1.dp, Color(0xFFE5E7EB), RoundedCornerShape(14.dp))
                            .padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "Rate this dish",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = Color(0xFF111827)
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            (1..5).forEach { star ->
                                Icon(
                                    imageVector = if (star <= reviewRating) Icons.Default.Star else Icons.Outlined.StarOutline,
                                    contentDescription = "$star stars",
                                    tint = if (star <= reviewRating) Color(0xFFFFC107) else Color(0xFF9CA3AF),
                                    modifier = Modifier
                                        .size(28.dp)
                                        .clickable { reviewRating = star }
                                )
                            }
                        }
                        OutlinedTextField(
                            value = reviewComment,
                            onValueChange = { reviewComment = it },
                            placeholder = { Text("Share your feedback (optional)...") },
                            minLines = 2,
                            maxLines = 4,
                            modifier = Modifier.fillMaxWidth()
                        )
                        Button(
                            onClick = {
                                onSubmitReview(reviewRating, reviewComment.trim()) {
                                    reviewComment = ""
                                    showReviewForm = false
                                }
                            },
                            enabled = !reviewsState.isSubmitting,
                            colors = ButtonDefaults.buttonColors(containerColor = accentTeal),
                            shape = RoundedCornerShape(10.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            if (reviewsState.isSubmitting) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(16.dp),
                                    color = Color.White,
                                    strokeWidth = 2.dp
                                )
                            } else {
                                Text("Submit Review", color = Color.White, fontWeight = FontWeight.SemiBold)
                            }
                        }
                    }
                }

                // Filter Chips Row (All Comments, Positive 3-5★, Critical 1-2★)
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    ReviewFilterChip(
                        label = "All Comments",
                        selected = reviewsState.selectedFilter == "all",
                        accentColor = accentTeal,
                        onClick = { onFilterReviews("all") }
                    )
                    ReviewFilterChip(
                        label = "Positive 😊 (3-5★)${if (reviewsState.positiveCount > 0) " · ${reviewsState.positiveCount}" else ""}",
                        selected = reviewsState.selectedFilter == "positive",
                        accentColor = accentTeal,
                        onClick = { onFilterReviews("positive") }
                    )
                    ReviewFilterChip(
                        label = "Critical 😐 (1-2★)${if (reviewsState.criticalCount > 0) " · ${reviewsState.criticalCount}" else ""}",
                        selected = reviewsState.selectedFilter == "critical",
                        accentColor = accentTeal,
                        onClick = { onFilterReviews("critical") }
                    )
                }

                if (!reviewsState.errorMessage.isNullOrBlank()) {
                    Text(
                        text = reviewsState.errorMessage,
                        color = Color(0xFFDC2626),
                        fontSize = 12.sp
                    )
                }

                when {
                    reviewsState.isLoading -> {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(vertical = 16.dp),
                            contentAlignment = Alignment.Center
                        ) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(24.dp),
                                color = accentTeal,
                                strokeWidth = 2.dp
                            )
                        }
                    }
                    reviewsState.reviews.isEmpty() -> {
                        Surface(
                            color = Color(0xFFF9FAFB),
                            shape = RoundedCornerShape(12.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                text = "No customer reviews in this category yet.",
                                fontSize = 13.sp,
                                color = Color(0xFF6B7280),
                                modifier = Modifier.padding(12.dp)
                            )
                        }
                    }
                    else -> {
                        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            reviewsState.reviews.forEach { rev ->
                                val displayName = rev.user_name?.takeIf { it.isNotBlank() } ?: "Customer"
                                val initial = displayName.firstOrNull()?.uppercaseChar()?.toString() ?: "C"
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                                    verticalAlignment = Alignment.Top
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .size(36.dp)
                                            .background(accentTeal, CircleShape),
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Text(
                                            text = initial,
                                            color = Color.White,
                                            fontWeight = FontWeight.Bold,
                                            fontSize = 14.sp
                                        )
                                    }

                                    Column(modifier = Modifier.weight(1f)) {
                                        Row(
                                            verticalAlignment = Alignment.CenterVertically,
                                            horizontalArrangement = Arrangement.spacedBy(6.dp)
                                        ) {
                                            Text(
                                                text = displayName,
                                                fontWeight = FontWeight.Bold,
                                                fontSize = 13.sp,
                                                color = Color(0xFF111827)
                                            )
                                            Surface(
                                                color = Color(0xFFF3F4F6),
                                                shape = RoundedCornerShape(6.dp),
                                                modifier = Modifier.border(
                                                    1.dp,
                                                    Color(0xFFE5E7EB),
                                                    RoundedCornerShape(6.dp)
                                                )
                                            ) {
                                                Row(
                                                    modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                                                    verticalAlignment = Alignment.CenterVertically,
                                                    horizontalArrangement = Arrangement.spacedBy(2.dp)
                                                ) {
                                                    Text(
                                                        text = rev.rating.toString(),
                                                        fontSize = 11.sp,
                                                        fontWeight = FontWeight.Bold,
                                                        color = Color(0xFF111827)
                                                    )
                                                    Icon(
                                                        imageVector = Icons.Default.Star,
                                                        contentDescription = null,
                                                        tint = Color(0xFFFFC107),
                                                        modifier = Modifier.size(11.dp)
                                                    )
                                                }
                                            }
                                            val timeText = rev.time_ago?.takeIf { it.isNotBlank() } ?: rev.created_at.orEmpty()
                                            if (timeText.isNotBlank()) {
                                                Text(
                                                    text = "· $timeText",
                                                    fontSize = 11.sp,
                                                    color = Color(0xFF6B7280)
                                                )
                                            }
                                        }

                                        if (!rev.comment.isNullOrBlank()) {
                                            Spacer(Modifier.height(4.dp))
                                            Text(
                                                text = rev.comment,
                                                fontSize = 13.sp,
                                                color = Color(0xFF374151),
                                                lineHeight = 18.sp
                                            )
                                        }
                                    }
                                }
                            }
                        }

                        if (reviewsState.hasMore) {
                            Button(
                                onClick = onLoadMoreReviews,
                                enabled = !reviewsState.isLoadingMore,
                                shape = RoundedCornerShape(50),
                                colors = ButtonDefaults.buttonColors(containerColor = accentTeal),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(46.dp)
                            ) {
                                if (reviewsState.isLoadingMore) {
                                    CircularProgressIndicator(
                                        modifier = Modifier.size(18.dp),
                                        color = Color.White,
                                        strokeWidth = 2.dp
                                    )
                                } else {
                                    Text(
                                        text = "See More Reviews",
                                        color = Color.White,
                                        fontWeight = FontWeight.SemiBold,
                                        fontSize = 14.sp
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun ReviewFilterChip(
    label: String,
    selected: Boolean,
    accentColor: Color,
    onClick: () -> Unit
) {
    Surface(
        color = if (selected) accentColor.copy(alpha = 0.08f) else Color(0xFFF3F4F6),
        shape = RoundedCornerShape(50),
        modifier = Modifier
            .border(
                width = 1.dp,
                color = if (selected) accentColor else Color.Transparent,
                shape = RoundedCornerShape(50)
            )
            .clip(RoundedCornerShape(50))
            .clickable { onClick() }
    ) {
        Text(
            text = label,
            color = if (selected) accentColor else Color(0xFF4B5563),
            fontSize = 12.sp,
            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Medium,
            maxLines = 1,
            softWrap = false,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp)
        )
    }
}
