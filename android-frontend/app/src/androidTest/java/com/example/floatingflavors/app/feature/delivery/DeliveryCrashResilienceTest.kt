package com.example.floatingflavors.app.feature.delivery

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import com.example.floatingflavors.app.core.ui.theme.FloatingFlavorsTheme
import com.example.floatingflavors.app.feature.delivery.presentation.*
import com.example.floatingflavors.app.feature.delivery.presentation.settings.*
import com.example.floatingflavors.app.feature.delivery.presentation.profile.*
import com.example.floatingflavors.app.core.util.TestTags
import org.junit.Rule
import org.junit.Test
import android.os.Build
import androidx.annotation.RequiresApi
import io.mockk.mockk

class DeliveryCrashResilienceTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun dashboardScreen_shouldNotCrashOnInit() {
        val viewModel = mockk<DeliveryDashboardViewModel>(relaxed = true)
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                DeliveryDashboardScreen(
                    viewModel = viewModel,
                    onViewDetails = {},
                    onLiveTracking = {}
                )
            }
        }
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_DASHBOARD_SCREEN).assertIsDisplayed()
    }

    @Test
    fun profileScreen_shouldNotCrashOnInit() {
        val viewModel = mockk<DeliveryProfileViewModel>(relaxed = true)
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                DeliveryProfileScreen(
                    viewModel = viewModel,
                    onEditProfile = {},
                    onVehicleInfo = {},
                    onDocuments = {},
                    onHelpSupport = {},
                    onLogout = {}
                )
            }
        }
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_PROFILE_SCREEN).assertIsDisplayed()
    }

    @Test
    fun documentsScreen_shouldNotCrashOnInit() {
        val viewModel = mockk<DeliveryDocumentsViewModel>(relaxed = true)
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                DeliveryDocumentsScreen(
                    viewModel = viewModel,
                    onBack = {}
                )
            }
        }
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_DOCUMENTS_SCREEN).assertIsDisplayed()
    }

    @Test
    fun vehicleScreen_shouldNotCrashOnInit() {
        val viewModel = mockk<DeliveryVehicleViewModel>(relaxed = true)
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                DeliveryVehicleScreen(
                    viewModel = viewModel,
                    onBack = {}
                )
            }
        }
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_VEHICLE_SCREEN).assertIsDisplayed()
    }

    @Test
    fun helpSupportScreen_shouldNotCrashOnInit() {
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                DeliveryHelpSupportScreen(
                    onBack = {},
                    onChatWithSupport = {}
                )
            }
        }
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_HELP_SUPPORT_SCREEN).assertIsDisplayed()
    }
}
