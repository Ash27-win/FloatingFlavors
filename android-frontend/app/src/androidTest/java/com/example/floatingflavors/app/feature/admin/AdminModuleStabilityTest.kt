package com.example.floatingflavors.app.feature.admin

import android.os.Build
import androidx.annotation.RequiresApi
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.navigation.compose.rememberNavController
import com.example.floatingflavors.app.core.navigation.AdminShell
import com.example.floatingflavors.app.core.ui.theme.FloatingFlavorsTheme
import com.example.floatingflavors.app.core.util.TestTags
import org.junit.Rule
import org.junit.Test

class AdminModuleStabilityTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testAdminModuleInitialization() {
        // GIVEN: Admin Shell is launched
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val rootNavController = rememberNavController()
                AdminShell(rootNavController = rootNavController)
            }
        }

        // 1. Verify Dashboard (Default Destination) is displayed
        composeTestRule.onNodeWithTag(TestTags.ADMIN_DASHBOARD_SCREEN).assertIsDisplayed()

        // 2. Verify Bottom Navigation items exist
        composeTestRule.onNodeWithContentDescription("Dashboard").assertExists()
        composeTestRule.onNodeWithContentDescription("Orders").assertExists()
        composeTestRule.onNodeWithContentDescription("Menu").assertExists()
        composeTestRule.onNodeWithContentDescription("Users").assertExists()
    }

    @RequiresApi(Build.VERSION_CODES.O)
    @Test
    fun testAdminNavigationStability() {
        // GIVEN: Admin Shell is launched
        composeTestRule.setContent {
            FloatingFlavorsTheme {
                val rootNavController = rememberNavController()
                AdminShell(rootNavController = rootNavController)
            }
        }

        // 1. Navigate to Orders
        composeTestRule.onNodeWithContentDescription("Orders").performClick()
        composeTestRule.onNodeWithTag(TestTags.ADMIN_ORDERS_SCREEN).assertIsDisplayed()

        // 2. Navigate to Menu (Inventory)
        composeTestRule.onNodeWithContentDescription("Menu").performClick()
        composeTestRule.onNodeWithTag(TestTags.ADMIN_INVENTORY_SCREEN).assertIsDisplayed()

        // 3. Navigate to Users List
        composeTestRule.onNodeWithContentDescription("Users").performClick()
        composeTestRule.onNodeWithTag(TestTags.ADMIN_USERS_SCREEN).assertIsDisplayed()

        // 4. Navigate back to Dashboard
        composeTestRule.onNodeWithContentDescription("Dashboard").performClick()
        composeTestRule.onNodeWithTag(TestTags.ADMIN_DASHBOARD_SCREEN).assertIsDisplayed()
    }
}
