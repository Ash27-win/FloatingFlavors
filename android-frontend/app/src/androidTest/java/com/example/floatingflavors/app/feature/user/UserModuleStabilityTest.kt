package com.example.floatingflavors.app.feature.user

import android.os.Build
import androidx.annotation.RequiresApi
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.navigation.compose.rememberNavController
import com.example.floatingflavors.app.core.navigation.UserShell
import com.example.floatingflavors.app.core.ui.theme.FloatingFlavorsTheme
import com.example.floatingflavors.app.core.util.TestTags
import org.junit.Rule
import org.junit.Test

class UserModuleStabilityTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testUserModuleInitialization() {
        // GIVEN: User Shell is launched
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val rootNavController = rememberNavController()
                UserShell(rootNavController = rootNavController)
            }
        }

        // 1. Verify Home Screen (Default Destination) is displayed
        composeTestRule.onNodeWithTag(TestTags.USER_HOME_SCREEN).assertIsDisplayed()

        // 2. Verify Bottom Navigation items exist
        composeTestRule.onNodeWithContentDescription("Home").assertExists()
        composeTestRule.onNodeWithContentDescription("Menu").assertExists()
        composeTestRule.onNodeWithContentDescription("Booking").assertExists()
        composeTestRule.onNodeWithContentDescription("Orders").assertExists()
        composeTestRule.onNodeWithContentDescription("Profile").assertExists()
    }

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testUserNavigationStability() {
        // GIVEN: User Shell is launched
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val rootNavController = rememberNavController()
                UserShell(rootNavController = rootNavController)
            }
        }

        // 1. Navigate to Menu
        composeTestRule.onNodeWithContentDescription("Menu").performClick()
        composeTestRule.onNodeWithTag(TestTags.USER_MENU_SCREEN).assertIsDisplayed()

        // 2. Navigate to Booking
        composeTestRule.onNodeWithContentDescription("Booking").performClick()
        composeTestRule.onNodeWithTag(TestTags.BOOKING_SCREEN).assertIsDisplayed()

        // 3. Navigate to Orders
        composeTestRule.onNodeWithContentDescription("Orders").performClick()
        composeTestRule.onNodeWithTag(TestTags.USER_ORDERS_SCREEN).assertIsDisplayed()

        // 4. Navigate to Settings (Profile)
        composeTestRule.onNodeWithContentDescription("Profile").performClick()
        composeTestRule.onNodeWithTag(TestTags.SETTINGS_SCREEN).assertIsDisplayed()
    }

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testChatbotFABPresence() {
        // GIVEN: User Shell is launched
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val rootNavController = rememberNavController()
                UserShell(rootNavController = rootNavController)
            }
        }

        // Verify that the AI Assistant FAB is displayed on the Home Screen
        composeTestRule.onNodeWithTag(TestTags.CHAT_FAB).assertIsDisplayed()
    }
}
