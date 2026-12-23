package com.example.floatingflavors.app.feature.menu.presentation

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.floatingflavors.app.feature.menu.data.MenuRepository
import com.example.floatingflavors.app.feature.menu.data.remote.dto.FoodReviewItemDto
import com.example.floatingflavors.app.feature.menu.data.remote.dto.MenuItemDto
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.launch
import java.io.File

data class FoodReviewsUiState(
    val menuItemId: Int = 0,
    val reviews: List<FoodReviewItemDto> = emptyList(),
    val averageRating: Float? = null,
    val totalReviews: Int = 0,
    val positiveCount: Int = 0,
    val criticalCount: Int = 0,
    val selectedFilter: String = "all",
    val isLoading: Boolean = false,
    val isLoadingMore: Boolean = false,
    val hasMore: Boolean = false,
    val isSubmitting: Boolean = false,
    val errorMessage: String? = null
)

class MenuViewModel(
    private val repository: MenuRepository = MenuRepository()
) : ViewModel() {

    // UI state as mutableStateOf so Compose recomposes when changed
    var isLoading by mutableStateOf(false)
        private set

    var errorMessage by mutableStateOf<String?>(null)
        private set

    var menuItems by mutableStateOf<List<MenuItemDto>>(emptyList())
        private set

    var reviewsState by mutableStateOf(FoodReviewsUiState())
        private set

    // one-off UI events (snackbar messages) — optional to collect
    private val _events = MutableSharedFlow<String>()
    val events: SharedFlow<String> = _events

    // ----- Load menu -----
    fun loadMenu() {
        isLoading = true
        errorMessage = null
        viewModelScope.launch {
            try {
                val response = repository.getMenu()
                if (response.success) {
                    menuItems = response.data ?: emptyList()
                } else {
                    errorMessage = response.message
                    // emit event too
                    _events.emit(response.message ?: "Failed to load menu")
                }
            } catch (e: Exception) {
                val msg = "Failed to load menu: ${e.message}"
                errorMessage = msg
                _events.emit(msg)
            } finally {
                isLoading = false
            }
        }
    }

    // ----- Add (with optional image) -----
    fun addMenuItemWithImage(
        name: String,
        description: String,
        price: Double,
        category: String,
        stock: Int, // ✅ Added Stock
        imageFile: File?,
        onSuccess: (() -> Unit)? = null
    ) {
        isLoading = true
        errorMessage = null
        viewModelScope.launch {
            try {
                val resp = repository.addMenuItemWithImage(
                    name = name,
                    description = description,
                    price = price,
                    category = category,
                    stock = stock, // ✅ Pass Stock
                    isAvailable = 1,
                    imageFile = imageFile
                )
                if (resp.success) {
                    onSuccess?.invoke()
                    loadMenu()
                    _events.emit(resp.message ?: "Added")
                } else {
                    errorMessage = resp.message
                    _events.emit(resp.message ?: "Add failed")
                }
            } catch (e: Exception) {
                val msg = "Failed to add item: ${e.message}"
                errorMessage = msg
                _events.emit(msg)
            } finally {
                isLoading = false
            }
        }
    }

    // ----- Delete -----
    fun deleteMenuItem(id: Int) {
        isLoading = true
        errorMessage = null
        viewModelScope.launch {
            try {
                val resp = repository.deleteMenuItem(id)
                if (resp.success) {
                    // remove locally to be responsive
                    menuItems = menuItems.filter { it.id?.toIntOrNull() != id }
                    _events.emit(resp.message ?: "Deleted")
                } else {
                    errorMessage = resp.message
                    _events.emit(resp.message ?: "Delete failed")
                }
            } catch (e: Exception) {
                val msg = "Delete failed: ${e.message}"
                errorMessage = msg
                _events.emit(msg)
            } finally {
                isLoading = false
            }
        }
    }

    // ----- Toggle availability (0/1) -----
    // Calls repository.updateMenuAvailability(id, isAvailable)
    fun toggleAvailability(id: Int, isAvailable: Int) {
        // optimistic UI: update locally first
        val oldList = menuItems
        menuItems = menuItems.map {
            if (it.id?.toIntOrNull() == id) it.copy(is_available = isAvailable.toString()) else it
        }

        viewModelScope.launch {
            try {
                val resp = repository.updateMenuAvailability(id, isAvailable)
                if (!resp.success) {
                    // rollback and show error
                    menuItems = oldList
                    errorMessage = resp.message
                    _events.emit(resp.message ?: "Update failed")
                } else {
                    _events.emit(resp.message ?: "Availability updated")
                }
            } catch (e: Exception) {
                // rollback on network error
                menuItems = oldList
                val msg = "Update failed: ${e.message}"
                errorMessage = msg
                _events.emit(msg)
            }
        }
    }

    // ----- Edit (update fields + optional image) -----
    fun editMenuItem(
        id: Int,
        name: String?,
        description: String?,
        price: Double?,
        category: String?,
        stock: Int?, // ✅ Added Stock
        isAvailable: Int?,
        imageFile: File? = null,
        onSuccess: (() -> Unit)? = null
    ) {
        isLoading = true
        errorMessage = null
        viewModelScope.launch {
            try {
                val resp = repository.updateMenuItemWithImage(
                    id = id,
                    name = name,
                    description = description,
                    price = price,
                    category = category,
                    stock = stock, // ✅ Pass Stock
                    isAvailable = isAvailable,
                    imageFile = imageFile
                )
                if (resp.success) {
                    loadMenu()
                    _events.emit(resp.message ?: "Updated")
                    onSuccess?.invoke()
                } else {
                    errorMessage = resp.message ?: "Update failed"
                    _events.emit(errorMessage!!)
                }
            } catch (e: Exception) {
                val msg = "Update failed: ${e.message}"
                errorMessage = msg
                _events.emit(msg)
            } finally {
                isLoading = false
            }
        }
    }

    // ----- Customer Reviews -----
    fun loadFoodReviews(menuItemId: Int, filter: String = "all") {
        reviewsState = reviewsState.copy(
            menuItemId = menuItemId,
            selectedFilter = filter,
            isLoading = true,
            errorMessage = null
        )
        viewModelScope.launch {
            try {
                val limit = 10
                val resp = repository.getFoodReviews(
                    menuItemId = menuItemId,
                    filter = filter,
                    limit = limit,
                    offset = 0
                )
                if (resp.success) {
                    val expectedForFilter = when (filter) {
                        "positive" -> resp.positive_count
                        "critical" -> resp.critical_count
                        else -> resp.total_reviews
                    }
                    reviewsState = reviewsState.copy(
                        reviews = resp.reviews,
                        averageRating = resp.average_rating,
                        totalReviews = resp.total_reviews,
                        positiveCount = resp.positive_count,
                        criticalCount = resp.critical_count,
                        isLoading = false,
                        hasMore = resp.reviews.size < expectedForFilter && resp.reviews.size >= limit
                    )
                } else {
                    reviewsState = reviewsState.copy(
                        isLoading = false,
                        errorMessage = resp.message ?: "Failed to load reviews"
                    )
                }
            } catch (e: Exception) {
                reviewsState = reviewsState.copy(
                    isLoading = false,
                    errorMessage = "Failed to load reviews: ${e.message}"
                )
            }
        }
    }

    fun loadMoreFoodReviews(menuItemId: Int) {
        if (reviewsState.isLoadingMore || !reviewsState.hasMore) return
        val filter = reviewsState.selectedFilter
        val offset = reviewsState.reviews.size
        reviewsState = reviewsState.copy(isLoadingMore = true, errorMessage = null)
        viewModelScope.launch {
            try {
                val limit = 10
                val resp = repository.getFoodReviews(
                    menuItemId = menuItemId,
                    filter = filter,
                    limit = limit,
                    offset = offset
                )
                if (resp.success) {
                    val merged = (reviewsState.reviews + resp.reviews).distinctBy { it.id }
                    val expectedForFilter = when (filter) {
                        "positive" -> resp.positive_count
                        "critical" -> resp.critical_count
                        else -> resp.total_reviews
                    }
                    reviewsState = reviewsState.copy(
                        reviews = merged,
                        averageRating = resp.average_rating,
                        totalReviews = resp.total_reviews,
                        positiveCount = resp.positive_count,
                        criticalCount = resp.critical_count,
                        isLoadingMore = false,
                        hasMore = merged.size < expectedForFilter && resp.reviews.size >= limit
                    )
                } else {
                    reviewsState = reviewsState.copy(
                        isLoadingMore = false,
                        errorMessage = resp.message ?: "Failed to load more reviews"
                    )
                }
            } catch (e: Exception) {
                reviewsState = reviewsState.copy(
                    isLoadingMore = false,
                    errorMessage = "Failed to load more reviews: ${e.message}"
                )
            }
        }
    }

    fun submitFoodReview(
        menuItemId: Int,
        userId: Int,
        rating: Int,
        comment: String?,
        onSuccess: () -> Unit = {}
    ) {
        reviewsState = reviewsState.copy(isSubmitting = true, errorMessage = null)
        viewModelScope.launch {
            try {
                val resp = repository.addFoodReview(
                    menuItemId = menuItemId,
                    userId = userId,
                    rating = rating,
                    comment = comment
                )
                if (resp.success) {
                    reviewsState = reviewsState.copy(
                        isSubmitting = false,
                        averageRating = resp.average_rating ?: reviewsState.averageRating,
                        totalReviews = resp.total_reviews
                    )
                    // Update local menuItems rating & review_count immediately
                    menuItems = menuItems.map { item ->
                        if (item.id?.toIntOrNull() == menuItemId) {
                            item.copy(
                                rating = resp.average_rating ?: item.rating,
                                review_count = resp.total_reviews
                            )
                        } else item
                    }
                    loadFoodReviews(menuItemId, reviewsState.selectedFilter)
                    onSuccess()
                } else {
                    reviewsState = reviewsState.copy(
                        isSubmitting = false,
                        errorMessage = resp.message ?: "Failed to submit review"
                    )
                }
            } catch (e: Exception) {
                reviewsState = reviewsState.copy(
                    isSubmitting = false,
                    errorMessage = "Failed to submit review: ${e.message}"
                )
            }
        }
    }
}


//package com.example.floatingflavors.app.feature.menu.presentation
//
//import androidx.compose.runtime.getValue
//import androidx.compose.runtime.mutableStateOf
//import androidx.compose.runtime.setValue
//import androidx.lifecycle.ViewModel
//import androidx.lifecycle.viewModelScope
//import com.example.floatingflavors.app.feature.menu.data.MenuRepository
//import com.example.floatingflavors.app.feature.menu.data.remote.dto.MenuItemDto
//import kotlinx.coroutines.launch
//import java.io.File
//
//class MenuViewModel : ViewModel() {
//    private val repository = MenuRepository()
//
//    var isLoading by mutableStateOf(false)
//        private set
//
//    // Expose errorMessage as public read-only property (UI can read it)
//    var errorMessage by mutableStateOf<String?>(null)
//        private set
//
//    var menuItems by mutableStateOf<List<MenuItemDto>>(emptyList())
////        private set
//
//    // Public helper to set error from UI/validation
//    fun setError(message: String?) {
//        errorMessage = message
//    }
//
//    fun clearError() {
//        errorMessage = null
//    }
//
//    fun loadMenu() {
//        isLoading = true
//        errorMessage = null
//        viewModelScope.launch {
//            try {
//                val response = repository.getMenu()
//                if (response.success) {
//                    menuItems = response.data ?: emptyList()
//                } else {
//                    errorMessage = response.message
//                }
//            } catch (e: Exception) {
//                errorMessage = "Failed to load menu: ${e.message}"
//            } finally {
//                isLoading = false
//            }
//        }
//    }
//
//    fun addMenuItem(
//        name: String,
//        description: String,
//        price: Double,
//        category: String,
//        onSuccess: () -> Unit
//    ) {
//        addMenuItemWithImage(name, description, price, category, null, onSuccess)
//    }
//
//    fun addMenuItemWithImage(
//        name: String,
//        description: String,
//        price: Double,
//        category: String,
//        imageFile: File?,
//        onSuccess: () -> Unit
//    ) {
//        isLoading = true
//        errorMessage = null
//        viewModelScope.launch {
//            try {
//                val response = repository.addMenuItemWithImage(
//                    name = name,
//                    description = description,
//                    price = price,
//                    category = category,
//                    isAvailable = 1,
//                    imageFile = imageFile
//                )
//                if (response.success) {
//                    onSuccess()
//                    loadMenu()
//                } else {
//                    errorMessage = response.message
//                }
//            } catch (e: Exception) {
//                errorMessage = "Failed to add item: ${e.message}"
//            } finally {
//                isLoading = false
//            }
//        }
//    }
//
//    fun deleteMenuItem(id: Int) {
//        viewModelScope.launch {
//            try {
//                isLoading = true
//                errorMessage = null
//                val resp = repository.deleteMenuItem(id)
//                if (resp.success) {
//                    loadMenu()
//                } else {
//                    errorMessage = resp.message
//                }
//            } catch (e: Exception) {
//                errorMessage = "Delete failed: ${e.message}"
//            } finally {
//                isLoading = false
//            }
//        }
//    }
//
//    fun toggleAvailability(id: Int, isAvailable: Int) {
//        viewModelScope.launch {
//            try {
//                isLoading = true
//                errorMessage = null
//                val resp = repository.updateMenuAvailability(id, isAvailable)
//                if (resp.success) {
//                    loadMenu()
//                } else {
//                    errorMessage = resp.message
//                }
//            } catch (e: Exception) {
//                errorMessage = "Update failed: ${e.message}"
//            } finally {
//                isLoading = false
//            }
//        }
//    }
//}
