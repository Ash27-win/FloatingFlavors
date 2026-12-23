package com.example.floatingflavors.app.feature.user.presentation.settings

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.floatingflavors.app.feature.user.data.settings.UserSettingsRepository

import kotlinx.coroutines.launch

class SettingsViewModel(
    application: android.app.Application,
    private val repository: UserSettingsRepository
) : androidx.lifecycle.AndroidViewModel(application) {

    // ✅ MAKE STATE OBSERVABLE
    var uiState by mutableStateOf<SettingsUiState>(SettingsUiState.Loading)
        private set

    fun loadSettings() {
        viewModelScope.launch {
            try {
                val userId = com.example.floatingflavors.app.core.UserSession.userId
                val response = repository.fetchSettings(userId)
                uiState = SettingsUiState.Success(response)
            } catch (e: Exception) {
                uiState = SettingsUiState.Error(e.message ?: "Something went wrong")
            }
        }
    }

    fun toggleNotification(enabled: Boolean) {
        viewModelScope.launch {
            val userId = com.example.floatingflavors.app.core.UserSession.userId
            repository.toggleNotification(userId, enabled)
            loadSettings()
        }
    }

    fun changeLanguage(language: String) {
        viewModelScope.launch {
            val userId = com.example.floatingflavors.app.core.UserSession.userId
            repository.updateLanguage(userId, language)
            loadSettings()
        }
    }

    fun logout(onLogoutSuccess: () -> Unit) {
        viewModelScope.launch {
            try {
                val userId = com.example.floatingflavors.app.core.UserSession.userId
                repository.logout(userId)
                
                // 🔥 CLEAR SESSION
                com.example.floatingflavors.app.core.auth.TokenManager.get(getApplication()).clearTokens()
                com.example.floatingflavors.app.core.UserSession.userId = 0
                
                onLogoutSuccess()
            } catch (e: Exception) {
                // Force logout anyway on error
                com.example.floatingflavors.app.core.auth.TokenManager.get(getApplication()).clearTokens()
                com.example.floatingflavors.app.core.UserSession.userId = 0
                onLogoutSuccess()
            }
        }
    }


    fun deleteAccount(onDeleted: () -> Unit, onError: (String) -> Unit = {}) {
        viewModelScope.launch {
            try {
                val userId = com.example.floatingflavors.app.core.UserSession.userId
                val response = repository.deleteAccount(userId)

                // Backend returns {"success": true/false} — actually handle it
                // (previously the response was ignored and the user stayed
                // "logged in" after a failed delete).
                if (response["success"] == true) {
                    // Clear session so the user is fully logged out
                    com.example.floatingflavors.app.core.auth.TokenManager.get(getApplication()).clearTokens()
                    com.example.floatingflavors.app.core.UserSession.userId = 0
                    onDeleted()
                } else {
                    onError("Could not delete your account. Please try again.")
                }
            } catch (e: Exception) {
                onError(e.message ?: "Could not delete your account. Please check your connection.")
            }
        }
    }
}



