package com.example.floatingflavors.app.core.navigation

import android.util.Log
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation.NavType
import androidx.navigation.compose.*
import androidx.navigation.navArgument
import com.example.floatingflavors.app.core.network.NetworkClient
import com.example.floatingflavors.app.feature.user.data.booking.BookingRepository
import com.example.floatingflavors.app.feature.user.data.booking_checkout.AddressCheckoutRepository
import com.example.floatingflavors.app.feature.user.data.settings.*
import com.example.floatingflavors.app.feature.user.presentation.UserHomeScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.BookingScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.BookingViewModel
import com.example.floatingflavors.app.feature.user.presentation.booking.EventMenuScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutAddressScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutAddressViewModel
import com.example.floatingflavors.app.feature.user.presentation.membership.MembershipScreen
import com.example.floatingflavors.app.feature.user.presentation.menu.UserMenuGridScreen
import com.example.floatingflavors.app.feature.user.presentation.settings.*
import com.example.floatingflavors.app.feature.user.presentation.settings.edit.*
import com.example.floatingflavors.app.feature.user.presentation.settings.savedAddress.*
import kotlinx.coroutines.launch
import androidx.compose.animation.*
import com.example.floatingflavors.app.chatbot.ChatRepository
import com.example.floatingflavors.app.feature.user.data.booking_checkout.CheckoutSummaryRepository
import com.example.floatingflavors.app.feature.user.data.booking_checkout.PaymentRepository
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutSummaryViewModel
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutPaymentScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutPaymentViewModel
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.CheckoutSummaryScreen
import com.example.floatingflavors.app.feature.user.presentation.booking.booking_checkout.OrderSuccessScreen
import com.example.floatingflavors.app.feature.orders.data.OrdersRepository
import com.example.floatingflavors.app.feature.user.data.order.UserOrdersRepository
import com.example.floatingflavors.app.feature.user.presentation.order.OrderDetailsScreen
import com.example.floatingflavors.app.feature.user.presentation.order.OrderDetailsViewModel
import com.example.floatingflavors.app.feature.user.presentation.order.UserOrdersScreen
import com.example.floatingflavors.app.feature.user.presentation.order.UserOrdersViewModel
import com.example.floatingflavors.app.feature.user.presentation.tracking.LiveOrderTrackingScreen
import com.example.floatingflavors.app.feature.user.presentation.notification.UserNotificationScreen
import com.example.floatingflavors.app.feature.user.presentation.tracking.LiveTrackingMapScreen
import com.example.floatingflavors.app.chatbot.ChatScreen
import com.example.floatingflavors.app.chatbot.model.ChatViewModel
import androidx.compose.ui.platform.LocalContext
import androidx.navigation.NavHostController
import com.example.floatingflavors.app.chatbot.data.ChatDatabase


@Composable
fun UserShell(
    rootNavController: NavHostController,
    startRoute: String = Screen.UserHome.route
) {
    val navController = rememberNavController()
    val backStack by navController.currentBackStackEntryAsState()
    val currentRoute = backStack?.destination?.route

    val hideBottomBar =
        currentRoute?.startsWith("user_booking_menu") == true ||
                currentRoute == Screen.UserNotifications.route


    // 🔥 SINGLE SOURCE OF TRUTH
    val addressViewModel = remember {
        AddressViewModel(AddressRepository(NetworkClient.addressApi))
    }

    val editAddressViewModel = remember {
        EditAddressViewModel(AddressRepository(NetworkClient.addressApi))
    }

    // CHECKOUT SCREEN ADDRESS
    val checkoutAddressVm = remember {
        CheckoutAddressViewModel(
            AddressCheckoutRepository(NetworkClient.addressCheckoutApi)
        )
    }

    val checkoutSummaryVm = remember {
        CheckoutSummaryViewModel(
            CheckoutSummaryRepository(NetworkClient.checkoutSummaryApi)
        )
    }

    val checkoutPaymentVm = remember {
        CheckoutPaymentViewModel(
            PaymentRepository(NetworkClient.paymentApi)
        )
    }

    // ✅ CONTEXT (REQUIRED FOR ROOM)
    val context = LocalContext.current

    // ✅ CHAT DATABASE + DAO (RESTORED)
    val chatDao = remember {
        ChatDatabase.getInstance(context).chatDao()
    }

    // ✅ CHAT VIEWMODEL (FIXED – dao passed)
    val chatViewModel = remember {
        ChatViewModel(
            ChatRepository(
                api = NetworkClient.chatApi,
                dao = chatDao
            )
        )
    }

    // 🔔 NOTIFICATION INTENT HANDLER
    // 🔔 NOTIFICATION INTENT HANDLER
    LaunchedEffect(Unit) {
        // 1. Cold Start / Pending
        if (com.example.floatingflavors.app.core.navigation.PendingNotification.hasPending()) {
            val pending = com.example.floatingflavors.app.core.navigation.PendingNotification.consume()
            pending?.let { (screen, refId) ->
                Log.d("USER_SHELL", "Handling Pending: $screen ref=$refId")
                if (screen == "OrderTrackingScreen") {
                    // Guard: route arg is NavType.IntType — a non-numeric refId
                    // (e.g. a booking id) would crash navigation.
                    refId.toIntOrNull()?.let { numericId ->
                        navController.navigate(
                            "user_order_tracking/$numericId/INDIVIDUAL"
                        )
                    }
                } else if (screen == "UserOrderDetails") {
                    navController.navigate(
                        Screen.UserOrderDetails.createRoute(refId)
                    )
                }
            }
        }

        // 2. Live Events (Foreground)
        com.example.floatingflavors.app.core.service.NotificationEventBus.events.collect { event ->
            if (event is com.example.floatingflavors.app.core.service.NotificationEvent.Navigate) {
                val screen = event.screen
                val refId = event.referenceId
                Log.d("USER_SHELL", "Handling Live Event: $screen ref=$refId")
                if (screen == "OrderTrackingScreen") {
                    refId?.toIntOrNull()?.let { numericId ->
                        navController.navigate("user_order_tracking/$numericId/INDIVIDUAL")
                    }
                } else if (screen == "UserOrderDetails") {
                    navController.navigate(Screen.UserOrderDetails.createRoute(refId ?: ""))
                }
            }
        }
    }

    Scaffold(
        bottomBar = {
            if (!hideBottomBar) {
                Surface(
                    tonalElevation = 0.dp,
                    shadowElevation = 8.dp,
                    color = Color.White
                ) {
                    NavigationBar(
                        containerColor = Color.White,
                        tonalElevation = 0.dp
                    ) {
                        val activeColor = Color(0xFFFF6B00)
                        val inactiveColor = Color(0xFF777777)
                        val navItemColors = NavigationBarItemDefaults.colors(
                            selectedIconColor = activeColor,
                            selectedTextColor = activeColor,
                            unselectedIconColor = inactiveColor,
                            unselectedTextColor = inactiveColor,
                            indicatorColor = Color(0xFFFFF1E8)
                        )

                        NavigationBarItem(
                            selected = currentRoute == Screen.UserHome.route,
                            onClick = {
                                navController.navigate(Screen.UserHome.route) {
                                    popUpTo(Screen.UserHome.route)
                                    launchSingleTop = true
                                }
                            },
                            icon = { Icon(Icons.Default.Home, null) },
                            label = { Text("Home") },
                            colors = navItemColors
                        )

                        NavigationBarItem(
                            selected = currentRoute == Screen.UserMenuGrid.route,
                            onClick = {
                                navController.navigate(Screen.UserMenuGrid.route) {
                                    launchSingleTop = true
                                }
                            },
                            icon = { Icon(Icons.Default.RestaurantMenu, null) },
                            label = { Text("Menu") },
                            colors = navItemColors
                        )

                        NavigationBarItem(
                            selected = currentRoute == Screen.UserBooking.route,
                            onClick = {
                                navController.navigate(Screen.UserBooking.route)
                            },
                            icon = { Icon(Icons.Default.EventAvailable, null) },
                            label = { Text("Booking") },
                            colors = navItemColors
                        )

                        NavigationBarItem(
                            selected = currentRoute == Screen.UserOrders.route,
                            onClick = {
                                navController.navigate(Screen.UserOrders.route)
                            },
                            icon = { Icon(Icons.Default.ReceiptLong, null) },
                            label = { Text("Orders") },
                            colors = navItemColors
                        )

                        NavigationBarItem(
                            selected = currentRoute == Screen.UserProfile.route,
                            onClick = {
                                navController.navigate(Screen.UserProfile.route)
                            },
                            icon = { Icon(Icons.Default.Settings, null) },
                            label = { Text("Settings") },
                            colors = navItemColors
                        )
                    }
                }
            }
        }
    ) { padding ->

        NavHost(
            navController = navController,
            startDestination = startRoute,
            modifier = Modifier.padding(padding)
        ) {

            composable(Screen.UserHome.route) {
                UserHomeScreen(
                    navController = navController,
                    chatViewModel = chatViewModel,
                    onBrowseMenu = {
                        navController.navigate(Screen.UserMenuGrid.route)
                    },
                    onBookingCatering = {
                        navController.navigate(Screen.UserBooking.route)
                    },
                    onOpenMembership = {
                        navController.navigate(Screen.UserMembership.route)
                    },
                    onOpenNotifications = {
                        navController.navigate(Screen.UserNotifications.route)
                    },
                    onOpenProfile = {
                        navController.navigate(Screen.UserProfile.route)
                    }
                )
            }

            composable(
                Screen.ChatBot.route,
                enterTransition = {
                    slideInVertically { it } + fadeIn()
                },
                exitTransition = {
                    slideOutVertically { it } + fadeOut()
                }
            ) {
                ChatScreen(
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    viewModel = chatViewModel,
                    onOpenCart = {
                        navController.navigate(Screen.UserMenuGrid.route) {
                            popUpTo(Screen.ChatBot.route) { inclusive = true }
                        }
                    }
                )
            }

            composable(Screen.UserMenuGrid.route) {
                UserMenuGridScreen() // untouched
            }

            composable(Screen.UserBooking.route) {
                val bookingVm = remember {
                    BookingViewModel(
                        BookingRepository(NetworkClient.bookingApi)
                    )
                }

                val snackbarHostState = remember { SnackbarHostState() }
                val coroutineScope = rememberCoroutineScope()

                BookingScreen(
                    vm = bookingVm,
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    onNavigateToMenu = { bookingId ->
                        // bookingId is already Int from BookingViewModel's navigation
                        navController.navigate(
                            Screen.UserBookingMenu.createRoute(bookingId)
                        )
                    },
                    onShowMessage = { message ->
                        coroutineScope.launch {
                            snackbarHostState.showSnackbar(message)
                        }
                    }
                )

                // Add Snackbar host
                SnackbarHost(
                    hostState = snackbarHostState,
                    modifier = Modifier.padding(16.dp)
                )
            }
            composable(
                route = Screen.UserBookingMenu.route,
                arguments = listOf(
                    navArgument("bookingId") { type = NavType.IntType }
                )
            ) { entry ->
                val bookingId = entry.arguments!!.getInt("bookingId")

                EventMenuScreen(
                    bookingId = bookingId,
                    onBack = {
                        navController.navigate(Screen.UserHome.route) {
                            popUpTo(Screen.UserHome.route) { inclusive = true }
                            launchSingleTop = true
                        }
                    },
                    onNavigateToCheckout = { bookingId ->
                        navController.navigate(
                            Screen.CheckoutAddress.createRoute(bookingId)
                        )
                    }
                )
            }

            // CHECKOUT SCREEN ADDRESS
            composable(
                route = Screen.CheckoutAddress.route,
                arguments = listOf(navArgument("bookingId") { type = NavType.IntType }),
                enterTransition = { slideInHorizontally { it } },
                exitTransition = { slideOutHorizontally { -it } }
            ) { entry ->
                val bookingId = entry.arguments!!.getInt("bookingId")

                CheckoutAddressScreen(
                    vm = checkoutAddressVm,
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    onBack = { navController.popBackStack() },
                    onAddAddress = {
                        navController.navigate(Screen.AddAddress.route)
                    },
                    onContinue = { addressId ->
                        navController.navigate(
                            Screen.CheckoutSummary.createRoute(bookingId, addressId)
                        )
                    }
                )
            }

            composable(
                route = Screen.CheckoutSummary.route,
                arguments = listOf(
                    navArgument("bookingId") { type = NavType.IntType },
                    navArgument("addressId") { type = NavType.IntType }
                ),
                enterTransition = { slideInHorizontally { it } },
                exitTransition = { slideOutHorizontally { -it } },
                popEnterTransition = { slideInHorizontally { -it } },
                popExitTransition = { slideOutHorizontally { it } }
            ) { entry ->
                val bookingId = entry.arguments!!.getInt("bookingId")
                val addressId = entry.arguments!!.getInt("addressId")

                CheckoutSummaryScreen(
                    vm = checkoutSummaryVm,
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    bookingId = bookingId,
                    addressId = addressId,
                    onBack = { navController.popBackStack() },
                    onChangeAddress = {
                        navController.popBackStack()
                    },
                    onContinue = {
                        navController.navigate(
                            Screen.CheckoutPayment.createRoute(bookingId, addressId)
                        )
                    }
                )
            }

            composable(
                route = Screen.CheckoutPayment.route,
                arguments = listOf(
                    navArgument("bookingId") { type = NavType.IntType },
                    navArgument("addressId") { type = NavType.IntType }
                ),
                enterTransition = { slideInHorizontally { it } },
                popExitTransition = { slideOutHorizontally { it } }
            ) { entry ->

                val bookingId = entry.arguments!!.getInt("bookingId")

                CheckoutPaymentScreen(
                    bookingId = bookingId,
                    totalAmount = checkoutSummaryVm.uiState.total,
                    vm = checkoutPaymentVm,
                    onBack = { navController.popBackStack() },
                    onPaymentSuccess = { txnId, method ->
                        navController.navigate(
                            Screen.OrderSuccess.createRoute(
                                txnId = txnId,
                                method = method
                            )
                        )
                    }
                )
            }

            composable(
                route = Screen.OrderSuccess.route,
                arguments = listOf(
                    navArgument("txnId") { type = NavType.StringType },
                    navArgument("method") { type = NavType.StringType }
                ),
                enterTransition = {
                    fadeIn() + scaleIn(initialScale = 0.9f)
                }
            ) { entry ->

                val txnId = entry.arguments!!.getString("txnId")!!
                val method = entry.arguments!!.getString("method")!!

                OrderSuccessScreen(
                    transactionId = txnId,
                    paymentMethod = method,
                    onBack = { navController.popBackStack() },
                    onBackToHome = {
                        navController.navigate(Screen.UserHome.route) {
                            popUpTo(Screen.UserHome.route) { inclusive = true }
                        }
                    }
                )
            }

            composable(Screen.UserOrders.route) {

                val vm = remember {
                    UserOrdersViewModel(
                        ordersRepository = OrdersRepository(),
                        bookingRepository = BookingRepository(NetworkClient.bookingApi),
                        userId = com.example.floatingflavors.app.core.UserSession.userId

                    )
                }

                UserOrdersScreen(
                    viewModel = vm,
                    onOpenOrderDetails = { orderId ->
                        navController.navigate(
                            Screen.UserOrderDetails.createRoute(orderId)
                        )
                    }
                )
            }

            composable(
                route = Screen.UserOrderDetails.route,
                arguments = listOf(
                    navArgument("orderId") { type = NavType.StringType }
                ),
                enterTransition = { slideInHorizontally { it } },
                exitTransition = { slideOutHorizontally { -it } }
            ) { entry ->

                val orderId = entry.arguments!!.getString("orderId")!!

                val orderDetailsVm = remember {
                    OrderDetailsViewModel(
                        ordersRepo = UserOrdersRepository(NetworkClient.userOrdersApi),
                        userId = com.example.floatingflavors.app.core.UserSession.userId
                    )
                }

                OrderDetailsScreen(
                    orderId = orderId,
                    viewModel = orderDetailsVm,
                    onBack = { navController.popBackStack() },
                    onTrack = {
                        // Non-numeric ids (e.g. event bookings "CAT12") cannot be tracked
                        // as food orders — guard against NumberFormatException.
                        orderId.toIntOrNull()?.let { numericId ->
                            navController.navigate(
                                Screen.UserOrderTracking.createRoute(
                                    orderId = numericId,
                                    type = "INDIVIDUAL" // or EVENT / COMPANY
                                )
                            )
                        }
                    }
                )
            }

            composable(
                route = "user_order_tracking/{orderId}/{orderType}",
                arguments = listOf(
                    navArgument("orderId") { type = NavType.IntType },
                    navArgument("orderType") { type = NavType.StringType }
                )
            ) { backStackEntry ->

                val orderId = backStackEntry.arguments!!.getInt("orderId")
                val orderType = backStackEntry.arguments!!.getString("orderType")!!

                LiveOrderTrackingScreen(
                    navController = navController,
                    orderId = orderId,
                    orderType = orderType
                )
            }

            composable(
                route = "live_map/{orderId}/{orderType}",
                arguments = listOf(
                    navArgument("orderId") { type = NavType.IntType },
                    navArgument("orderType") { type = NavType.StringType }
                )
            ) { backStackEntry ->

                val orderId = backStackEntry.arguments!!.getInt("orderId")
                val orderType = backStackEntry.arguments!!.getString("orderType")!!

                LiveTrackingMapScreen(
                    navController = navController,
                    orderId = orderId,
                    orderType = orderType
                )
            }



            composable(Screen.UserProfile.route) {

                val context = LocalContext.current
                val application = context.applicationContext as android.app.Application

                val settingsVm = remember {
                    SettingsViewModel(
                        application,
                        UserSettingsRepository(NetworkClient.userSettingsApi)
                    )
                }

                SettingsScreen(
                    viewModel = settingsVm,
                    onBack = { navController.popBackStack() },
                    onEditProfileClick = {
                        navController.navigate(Screen.EditProfile.route)
                    },
                    onNavigateTerms = {
                        navController.navigate(Screen.TermsOfService.route)
                    },
                    onNavigatePrivacy = {
                        navController.navigate(Screen.PrivacyPolicy.route)
                    },
                    onSavedAddressClick = {
                        navController.navigate(Screen.SavedAddresses.route)
                    },
                    onMyOrdersClick = {
                        navController.navigate(Screen.UserOrders.route) {
                            launchSingleTop = true
                        }
                    },
                    onLogoutSuccess = {
                        Log.d("LOGOUT", "Root navigation triggered")
                        // 🔥 THIS IS THE MISSING PIECE
                        rootNavController.navigate(Screen.Login.route) {
                            popUpTo(Screen.UserRoot.route) { inclusive = true }
                            launchSingleTop = true
                        }
                    }
                )
            }

            composable(Screen.EditProfile.route) {

                val editProfileVm = remember {
                    EditProfileViewModel(
                        EditProfileRepository(NetworkClient.editProfileApi)
                    )
                }

                EditProfileScreen(
                    viewModel = editProfileVm,
                    onBack = { navController.popBackStack() }
                )
            }

            composable(Screen.TermsOfService.route) {
                TermsOfServiceScreen { navController.popBackStack() }
            }

            composable(Screen.PrivacyPolicy.route) {
                PrivacyPolicyScreen { navController.popBackStack() }
            }

            composable(Screen.SavedAddresses.route) {
                SavedAddressScreen(
                    vm = addressViewModel,
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    onBack = { navController.popBackStack() },
                    onAdd = {
                        navController.navigate(Screen.AddAddress.route)
                    },
                    onEdit = { addressId ->
                        navController.navigate(
                            Screen.EditAddress.createRoute(addressId)
                        )
                    }
                )
            }

            composable(Screen.AddAddress.route) {
                AddAddressScreen(
                    vm = addressViewModel,
                    userId = com.example.floatingflavors.app.core.UserSession.userId,
                    onBack = { navController.popBackStack() }
                )
            }

            composable(
                route = Screen.EditAddress.route,
                arguments = listOf(navArgument("addressId") {
                    type = NavType.IntType
                })
            ) { entry ->
                val addressId = entry.arguments!!.getInt("addressId")

                // firstOrNull: the address list can be empty (fresh VM after process
                // death, or id not present) — first {} threw NoSuchElementException.
                val address = addressViewModel.addresses
                    .firstOrNull { it.id == addressId }

                if (address == null) {
                    androidx.compose.foundation.layout.Box(
                        modifier = Modifier.padding(24.dp),
                        contentAlignment = androidx.compose.ui.Alignment.Center
                    ) {
                        Text("Address not found")
                    }
                } else {
                    EditAddressScreen(
                        vm = editAddressViewModel,
                        address = address,
                        userId = com.example.floatingflavors.app.core.UserSession.userId,
                        onBack = { navController.popBackStack() }
                    )
                }
            }

            composable(Screen.UserMembership.route) {
                MembershipScreen(navController)
            }

            composable(Screen.UserNotifications.route) {
                UserNotificationScreen(
                    onClose = {
                        navController.popBackStack()
                    },
                    onOpenReference = { ref ->
                        // Open the related order (handles numeric ids and
                        // "CAT…" booking ids — details screen shows a clear
                        // state for the latter instead of crashing).
                        navController.navigate(Screen.UserOrderDetails.createRoute(ref))
                    }
                )
            }
        }
    }
}