package com.example.floatingflavors.app.feature.menu.data.remote.dto

data class FoodReviewItemDto(
    val id: Int = 0,
    val user_id: Int = 0,
    val user_name: String? = null,
    val rating: Int = 0,
    val comment: String? = null,
    val created_at: String? = null,
    val time_ago: String? = null
)

data class FoodReviewsResponseDto(
    val success: Boolean = false,
    val message: String? = null,
    val average_rating: Float? = null,
    val total_reviews: Int = 0,
    val positive_count: Int = 0,
    val critical_count: Int = 0,
    val reviews: List<FoodReviewItemDto> = emptyList()
)

data class AddFoodReviewRequestDto(
    val menu_item_id: Int,
    val user_id: Int,
    val rating: Int,
    val comment: String? = null,
    val order_id: Int? = null
)

data class AddFoodReviewResponseDto(
    val success: Boolean = false,
    val message: String? = null,
    val average_rating: Float? = null,
    val total_reviews: Int = 0
)
