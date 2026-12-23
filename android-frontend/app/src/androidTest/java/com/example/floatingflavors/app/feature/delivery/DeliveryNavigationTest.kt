package com.example.floatingflavors.app.feature.delivery

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import com.example.floatingflavors.app.core.navigation.DeliveryShell
import com.example.floatingflavors.app.core.ui.theme.FloatingFlavorsTheme
import com.example.floatingflavors.app.core.util.TestTags
import org.junit.Rule
import org.junit.Test
import androidx.navigation.compose.rememberNavController
import android.os.Build
import androidx.annotation.RequiresApi

class DeliveryNavigationTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testDeliveryModuleNavigationFlow() {
        // GIVEN: The Delivery Module is launched (bypassing root Auth for isolation)
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val navController = rememberNavController()
                val rootNavController = rememberNavController() // Mock root
                DeliveryShell(
                    rootNavController = rootNavController
                )
            }
        }

        // 1. Verify Dashboard screen is displayed
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_DASHBOARD_SCREEN).assertIsDisplayed()

        // 2. Navigate to Profile via Bottom Bar
        composeTestRule.onNodeWithContentDescription("Profile").performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_PROFILE_SCREEN).assertIsDisplayed()

        // 3. Open Documents from Profile
        composeTestRule.onNodeWithTag(TestTags.ITEM_DOCUMENTS).performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_DOCUMENTS_SCREEN).assertIsDisplayed()
        
        // 4. Go Back to Profile
        composeTestRule.onNodeWithContentDescription("Back").performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_PROFILE_SCREEN).assertIsDisplayed()

        // 5. Open Vehicle Information
        composeTestRule.onNodeWithTag(TestTags.ITEM_VEHICLE_INFO).performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_VEHICLE_SCREEN).assertIsDisplayed()

        // 6. Go Back to Profile
        composeTestRule.onNodeWithContentDescription("Back").performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_PROFILE_SCREEN).assertIsDisplayed()

        // 7. Open Help & Support
        composeTestRule.onNodeWithTag(TestTags.ITEM_HELP_SUPPORT).performClick()
        composeTestRule.onNodeWithTag(TestTags.DELIVERY_HELP_SUPPORT_SCREEN).assertIsDisplayed()
    }
}
