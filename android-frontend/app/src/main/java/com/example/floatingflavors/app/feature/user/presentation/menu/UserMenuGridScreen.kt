package com.example.floatingflavors.app.feature.user.presentation.menu

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.testTag
import com.example.floatingflavors.app.core.util.TestTags
import androidx.lifecycle.viewmodel.compose.viewModel
import coil.compose.AsyncImage
import com.example.floatingflavors.app.feature.menu.data.remote.dto.MenuItemDto
import com.example.floatingflavors.app.feature.menu.presentation.FoodDetailsBottomSheet
import com.example.floatingflavors.app.feature.menu.presentation.MenuViewModel
import com.example.floatingflavors.app.feature.user.data.cart.dto.CartItemDto
import com.example.floatingflavors.app.feature.user.presentation.menu.cart.*
import com.example.floatingflavors.app.feature.user.presentation.menu.checkout.CheckoutBottomSheet
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.OrderSuccessScreen

@Composable
fun UserMenuGridScreen(
    menuVm: MenuViewModel = viewModel(),
    cartVm: CartViewModel = viewModel(),
    onItemClick: (MenuItemDto) -> Unit = {}
) {
    // 🔥 TEMP USER ID (SessionManager removed ONLY)
    val userId = com.example.floatingflavors.app.core.UserSession.userId

    val cartState by cartVm.uiState.collectAsState()
    val cartItems: List<CartItemDto> =
        (cartState as? CartUiState.Success)?.items ?: emptyList<CartItemDto>()
    val cartBadgeCount = cartItems.sumOf { it.quantity }

    var showCart by remember { mutableStateOf(false) }
    var showCheckout by remember { mutableStateOf(false) }
    var showOrderSuccess by remember { mutableStateOf(false) }
    var selectedDetailItem by remember { mutableStateOf<MenuItemDto?>(null) }

    LaunchedEffect(Unit) {
        menuVm.loadMenu()
        cartVm.loadCart(userId)
    }

    Box(Modifier.fillMaxSize().testTag(TestTags.USER_MENU_SCREEN)) {

        Column(
            Modifier
                .fillMaxSize()
                .background(Color(0xFFEBEBEB))
        ) {

            /* ---------- TOP BAR ---------- */
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column(Modifier.weight(1f)) {
                    Text("Menu", fontSize = 22.sp, fontWeight = FontWeight.Bold)
                    Text("Browse our delicious offerings", fontSize = 13.sp, color = Color.Gray)
                }

                Box(Modifier.clickable { showCart = true }.testTag("cart_icon_button")) {
                    Icon(Icons.Default.ShoppingCart, null, Modifier.size(28.dp))

                    if (cartBadgeCount > 0) {
                        Box(
                            Modifier
                                .size(18.dp)
                                .align(Alignment.TopEnd)
                                .offset(6.dp, (-6).dp)
                                .background(Color(0xFF00C853), CircleShape),
                            contentAlignment = Alignment.Center
                        ) {
                            Text(
                                cartBadgeCount.toString(),
                                color = Color.White,
                                fontSize = 10.sp,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    }
                }
            }

            /* ---------- SEARCH (live client-side filter) ---------- */
            var searchQuery by remember { mutableStateOf("") }
            Row(
                Modifier
                    .padding(horizontal = 16.dp)
                    .fillMaxWidth()
                    .height(48.dp)
                    .clip(RoundedCornerShape(14.dp))
                    .background(Color.White),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(Icons.Default.Search, null, tint = Color.Gray, modifier = Modifier.padding(start = 12.dp))
                BasicTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it },
                    singleLine = true,
                    modifier = Modifier.weight(1f).padding(horizontal = 8.dp),
                    textStyle = androidx.compose.material3.LocalTextStyle.current.copy(
                        color = Color.Black,
                        fontSize = 14.sp
                    ),
                    decorationBox = { innerTextField ->
                        if (searchQuery.isEmpty()) {
                            Text("Search for dishes...", color = Color.Gray, fontSize = 14.sp)
                        }
                        innerTextField()
                    }
                )
                if (searchQuery.isNotEmpty()) {
                    IconButton(onClick = { searchQuery = "" }) {
                        Icon(
                            Icons.Default.Close,
                            contentDescription = "Clear search",
                            tint = Color.Gray,
                            modifier = Modifier.size(18.dp)
                        )
                    }
                } else {
                    Spacer(Modifier.width(12.dp))
                }
            }

            Spacer(Modifier.height(12.dp))

            /* ---------- CATEGORY CHIPS (derived from real menu data) ---------- */
            val categories = remember(menuVm.menuItems) {
                listOf("All") + menuVm.menuItems
                    .mapNotNull { it.category?.takeIf { c -> c.isNotBlank() } }
                    .distinct()
                    .sorted()
            }
            var selectedCategory by remember { mutableStateOf("All") }

            Row(
                Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                categories.forEach { category ->
                    val selected = category == selectedCategory
                    Box(
                        modifier = Modifier
                            .clip(RoundedCornerShape(50))
                            .background(if (selected) Color(0xFF00B14F) else Color.White)
                            .clickable { selectedCategory = category }
                            .padding(horizontal = 14.dp, vertical = 8.dp)
                    ) {
                        Text(
                            category,
                            fontSize = 13.sp,
                            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
                            color = if (selected) Color.White else Color.DarkGray
                        )
                    }
                }
            }

            Spacer(Modifier.height(12.dp))

            /* ---------- FILTERED LIST ---------- */
            val query = searchQuery.trim()
            val filteredItems = menuVm.menuItems.filter { menuItem ->
                val categoryOk = selectedCategory == "All" ||
                    menuItem.category.equals(selectedCategory, ignoreCase = true)
                val queryOk = query.isEmpty() ||
                    menuItem.name?.contains(query, ignoreCase = true) == true ||
                    menuItem.description?.contains(query, ignoreCase = true) == true
                categoryOk && queryOk
            }

            when {
                /* Loading: first fetch in flight */
                menuVm.isLoading && menuVm.menuItems.isEmpty() -> {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF00B14F))
                    }
                }

                /* Error: nothing to show + a real Retry */
                menuVm.errorMessage != null && menuVm.menuItems.isEmpty() -> {
                    Column(
                        Modifier.fillMaxSize().padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text("⚠️", fontSize = 34.sp)
                        Spacer(Modifier.height(8.dp))
                        Text(
                            menuVm.errorMessage ?: "Failed to load menu",
                            color = Color.Gray,
                            textAlign = androidx.compose.ui.text.style.TextAlign.Center
                        )
                        Spacer(Modifier.height(16.dp))
                        Button(
                            onClick = { menuVm.loadMenu() },
                            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF00B14F))
                        ) { Text("Retry") }
                    }
                }

                /* Empty: filter/category matched nothing */
                filteredItems.isEmpty() -> {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Text("🍽️", fontSize = 34.sp)
                            Spacer(Modifier.height(8.dp))
                            Text(
                                if (menuVm.menuItems.isEmpty()) "No dishes available yet"
                                else "No dishes match your search",
                                color = Color.Gray
                            )
                        }
                    }
                }

                else -> LazyVerticalGrid(
                    columns = GridCells.Fixed(2),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    items(filteredItems) { menuItem ->

                    // 🔑 FINAL FIX: convert String? → Int ONCE
                    val menuId = menuItem.id?.toIntOrNull() ?: return@items

                    val cartItem = cartItems.firstOrNull { cart ->
                        cart.menuItemId == menuId
                    }

                    val quantity = cartItem?.quantity ?: 0

                    MenuGridCard(
                        item = menuItem,
                        quantity = quantity,
                        onAdd = {
                            cartVm.add(
                                userId = userId,
                                menuId = menuId,          // ✅ Int
                                price = menuItem.price
                                    ?.toString()
                                    ?.toDoubleOrNull()
                                    ?.toInt()
                                    ?: 0
                            )
                        },
                        onIncrease = {
                            cartItem?.let {
                                cartVm.increase(userId, it.cartItemId)
                            }
                        },
                        onDecrease = {
                            cartItem?.let {
                                if (it.quantity > 1)
                                    cartVm.decrease(userId, it.cartItemId)
                                else
                                    cartVm.remove(userId, it.cartItemId)
                            }
                        },
                        onClick = {
                            selectedDetailItem = menuItem
                            onItemClick(menuItem)
                        }
                    )
                    }
                }
            }
        }

        selectedDetailItem?.let { detailItem ->
            val detailMenuId = detailItem.id?.toIntOrNull()
            val detailCartItem = cartItems.firstOrNull { it.menuItemId == detailMenuId }
            LaunchedEffect(detailMenuId) {
                if (detailMenuId != null) menuVm.loadFoodReviews(detailMenuId, "all")
            }
            FoodDetailsBottomSheet(
                item = detailItem,
                isAdmin = false,
                onDismiss = { selectedDetailItem = null },
                cartQuantity = detailCartItem?.quantity ?: 0,
                onAddToCart = {
                    if (detailMenuId != null) {
                        cartVm.add(
                            userId = userId,
                            menuId = detailMenuId,
                            price = detailItem.price?.toDoubleOrNull()?.toInt() ?: 0
                        )
                    }
                },
                onIncreaseCart = {
                    detailCartItem?.let { cartVm.increase(userId, it.cartItemId) }
                },
                onDecreaseCart = {
                    detailCartItem?.let {
                        if (it.quantity > 1) cartVm.decrease(userId, it.cartItemId)
                        else cartVm.remove(userId, it.cartItemId)
                    }
                },
                reviewsState = menuVm.reviewsState,
                onFilterReviews = { filter -> if (detailMenuId != null) menuVm.loadFoodReviews(detailMenuId, filter) },
                onLoadMoreReviews = { if (detailMenuId != null) menuVm.loadMoreFoodReviews(detailMenuId) },
                onSubmitReview = { rating, comment, onDone ->
                    if (detailMenuId != null) {
                        menuVm.submitFoodReview(detailMenuId, userId, rating, comment, onDone)
                    }
                }
            )
        }

        /* ---------- CART ---------- */
        /* ---------- CART ---------- */
        if (showCart && cartItems.isNotEmpty()) {

            val state = cartState as CartUiState.Success

            UserCartBottomSheet(
                items = state.items.map { item ->
                    CartItemUi(
                        cartItemId = item.cartItemId,
                        name = item.name,
                        price = item.price,
                        quantity = item.quantity
                    )
                },
                totalAmount = state.total,
                onDismiss = { showCart = false },
                onIncrease = { cartVm.increase(userId, it.cartItemId) },
                onDecrease = {
                    if (it.quantity > 1)
                        cartVm.decrease(userId, it.cartItemId)
                    else
                        cartVm.remove(userId, it.cartItemId)
                },
                onRemove = { cartVm.remove(userId, it.cartItemId) },
                onCheckout = {
                    showCart = false
                    showCheckout = true
                }
            )
        }

        if (showCheckout) {
            CheckoutBottomSheet(
                cartVm = cartVm,
                onDismiss = { showCheckout = false },
                onOrderPlaced = {
                    showCheckout = false
                    showOrderSuccess = true
                }
            )
        }

        if (showOrderSuccess) {
            AlertDialog(
                onDismissRequest = { showOrderSuccess = false },
                confirmButton = {
                    TextButton(onClick = { showOrderSuccess = false }) {
                        Text("OK")
                    }
                },
                title = { Text("Order Placed") },
                text = { Text("Your order has been placed successfully!") }
            )
        }
    }
}

/* ---------------- MENU GRID CARD (UNCHANGED UI) ---------------- */

@Composable
private fun MenuGridCard(
    item: MenuItemDto,
    quantity: Int,
    onAdd: () -> Unit,
    onIncrease: () -> Unit,
    onDecrease: () -> Unit,
    onClick: () -> Unit
) {
    // ✅ CORRECT image field
    val fullImageUrl: String? =
        when {
            !item.image_full.isNullOrBlank() ->
                item.image_full

            else -> null
        }

    // 🔥 STOCK LOGIC
    val stock = item.stock?.toIntOrNull() ?: 10 // Default safe
    val isAvailable = (item.is_available?.toIntOrNull() ?: 1) == 1
    val isSoldOut = stock <= 0 || !isAvailable
    val isLowStock = !isSoldOut && stock <= 5

    Column(
        Modifier
            .clip(RoundedCornerShape(16.dp))
            .background(if (isSoldOut) Color(0xFFF5F5F5) else Color.White) // Dim background if sold out
            .clickable { onClick() } // Allow viewing details even if sold out (sheet disables ADD)
            .padding(10.dp)
            .alpha(if (isSoldOut) 0.6f else 1f) // Alpha fade
    ) {

        Box {
            // ✅ MENU GRID IMAGE (FIGMA SAFE)
            AsyncImage(
                model = fullImageUrl,
                contentDescription = item.name,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(120.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(Color(0xFFE0E0E0)),
                contentScale = ContentScale.Crop,
                colorFilter = if (isSoldOut) androidx.compose.ui.graphics.ColorFilter.colorMatrix(
                    androidx.compose.ui.graphics.ColorMatrix().apply { setToSaturation(0f) } // Grayscale
                ) else null
            )

            // 🔥 SOLD OUT OVERLAY
            if (isSoldOut) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(120.dp)
                        .clip(RoundedCornerShape(12.dp))
                        .background(Color.Black.copy(alpha = 0.4f)),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        "SOLD OUT",
                        color = Color.White,
                        fontWeight = FontWeight.Bold,
                        fontSize = 14.sp
                    )
                }
            }
        }

        Spacer(Modifier.height(8.dp))

        Text(
            text = item.name ?: "-",
            fontWeight = FontWeight.Bold,
            fontSize = 15.sp,
            maxLines = 1,
            overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis
        )

        // 🔥 LOW STOCK ALERT
        if (isLowStock) {
            Spacer(Modifier.height(4.dp))
            Text(
                "🔥 Only $stock Left!",
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFFFF3D00),
                maxLines = 1
            )
        } else {
            Text(
                text = item.category ?: "",
                fontSize = 12.sp,
                color = Color.Gray,
                maxLines = 1,
                overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis
            )
        }

        Spacer(Modifier.height(10.dp))

        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {

            Text(
                "₹${item.price ?: 0}",
                fontWeight = FontWeight.Bold,
                fontSize = 15.sp,
                color = if (isSoldOut) Color.Gray else Color(0xFF00A86B)
            )

            Spacer(Modifier.weight(1f))

            if (isSoldOut) {
                Box(
                    Modifier
                        .height(34.dp)
                        .clip(RoundedCornerShape(17.dp))
                        .background(Color.LightGray)
                        .padding(horizontal = 12.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Text("Sold Out", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 11.sp)
                }
            } else if (quantity == 0) {
                Box(
                    Modifier
                        .height(34.dp)
                        .clip(RoundedCornerShape(17.dp))
                        .background(Color(0xFF00B14F))
                        .clickable { onAdd() }
                        .padding(horizontal = 14.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Text("+ Add", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                }
            } else {
                Row(
                    Modifier
                        .height(34.dp)
                        .clip(RoundedCornerShape(17.dp))
                        .background(Color(0xFF00B14F))
                        .padding(horizontal = 8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        "−",
                        color = Color.White,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier
                            .clickable { onDecrease() }
                            .padding(horizontal = 6.dp)
                    )
                    Text(
                        "$quantity",
                        color = Color.White,
                        fontWeight = FontWeight.Bold,
                        fontSize = 13.sp,
                        modifier = Modifier.padding(horizontal = 4.dp)
                    )
                    Text(
                        "+",
                        color = Color.White,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier
                            .clickable {
                                if (quantity < stock) onIncrease()
                            }
                            .padding(horizontal = 6.dp)
                    )
                }
            }
        }
    }
}













//import android.util.Log
//import androidx.compose.foundation.layout.*
//import androidx.compose.foundation.lazy.LazyColumn
//import androidx.compose.foundation.lazy.items
//import androidx.compose.material3.*
//import androidx.compose.runtime.Composable
//import androidx.compose.runtime.LaunchedEffect
//import androidx.compose.ui.Alignment
//import androidx.compose.ui.Modifier
//import androidx.compose.ui.unit.dp
//import androidx.compose.ui.platform.LocalContext
//import androidx.lifecycle.viewmodel.compose.viewModel
//import coil.compose.AsyncImage
//import coil.request.ImageRequest
//import com.example.floatingflavors.app.feature.menu.presentation.MenuViewModel
//import com.example.floatingflavors.app.feature.menu.data.remote.dto.MenuItemDto
//import androidx.compose.ui.text.style.TextAlign
//
//@Composable
//fun UserMenuScreen(
//    vm: MenuViewModel = viewModel()
//) {
//    // read ViewModel state directly (Compose observes these)
//    val isLoading = vm.isLoading
//    val error = vm.errorMessage
//    val items = vm.menuItems
//
//    // load menu once
//    LaunchedEffect(Unit) {
//        vm.loadMenu()
//    }
//
//    Column(
//        modifier = Modifier
//            .fillMaxSize()
//            .padding(12.dp)
//    ) {
//        Text("Menu", style = MaterialTheme.typography.titleLarge)
//        Spacer(Modifier.height(8.dp))
//
//        when {
//            isLoading -> {
//                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
//                    CircularProgressIndicator()
//                }
//            }
//
//            !error.isNullOrEmpty() -> {
//                Text(error ?: "Unknown error", color = MaterialTheme.colorScheme.error)
//            }
//
//            items.isEmpty() -> {
//                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
//                    Text("No items yet")
//                }
//            }
//
//            else -> {
//                LazyColumn(modifier = Modifier.fillMaxSize()) {
//                    items(items) { item ->
//                        MenuRow(item = item)
//                    }
//                }
//            }
//        }
//    }
//}
//
//@Composable
//private fun MenuRow(item: MenuItemDto) {
//    val ctx = LocalContext.current
//    val url = item.image_url ?: ""
//
//    LaunchedEffect(item.id) {
//        Log.d("UserMenu", "LOAD_IMAGE -> id=${item.id} url=$url")
//    }
//
//    Card(
//        modifier = Modifier
//            .fillMaxWidth()
//            .padding(vertical = 6.dp)
//    ) {
//        Row(
//            modifier = Modifier
//                .fillMaxWidth()
//                .padding(12.dp)
//        ) {
//            if (url.isNotBlank()) {
//                val request = ImageRequest.Builder(ctx)
//                    .data(url)
//                    .crossfade(true)
//                    .listener(
//                        onSuccess = { _request, _metadata ->
//                            Log.d("Coil", "Loaded image: $url")
//                        },
//                        onError = { _request, throwable ->
//                            val type = throwable?.javaClass?.simpleName ?: "UnknownError"
//                            val msg = throwable?.toString() ?: "no message"
//                            Log.e("Coil", "Failed load: $url -> $type: $msg")
//                        }
//                    )
//                    .build()
//
//                AsyncImage(
//                    model = request,
//                    contentDescription = item.name,
//                    modifier = Modifier.size(80.dp)
//                )
//            } else {
//                Box(modifier = Modifier.size(80.dp), contentAlignment = Alignment.Center) {
//                    Text(
//                        "No\nImage",
//                        style = MaterialTheme.typography.bodySmall,
//                        textAlign = TextAlign.Center
//                    )
//                }
//            }
//
//            Spacer(Modifier.width(12.dp))
//
//            Column(modifier = Modifier.weight(1f)) {
//                Text(item.name, style = MaterialTheme.typography.titleMedium)
//                item.description?.let {
//                    Spacer(Modifier.height(4.dp))
//                    Text(it, style = MaterialTheme.typography.bodySmall)
//                }
//                Spacer(Modifier.height(6.dp))
//                Text("₹ ${item.price}", style = MaterialTheme.typography.bodyMedium)
//            }
//        }
//    }
//}
