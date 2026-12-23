package com.example.floatingflavors.app.feature.user.presentation.membership

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.*
import androidx.datastore.preferences.preferencesDataStore
import com.example.floatingflavors.app.core.network.NetworkClient
import com.example.floatingflavors.app.feature.user.data.membership.dto.UserMembershipDto
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map

val Context.membershipDataStore: DataStore<Preferences> by preferencesDataStore(name = "membership_preferences")

class MembershipManager(private val context: Context) {

    companion object {
        private val ACTIVE_PLAN_NAME = stringPreferencesKey("active_plan_name")
        private val DISCOUNT_PERCENTAGE = intPreferencesKey("discount_percentage")
        private val FREE_DELIVERY = booleanPreferencesKey("free_delivery")
        private val EXPIRY_DATE = stringPreferencesKey("expiry_date")
    }

    val currentMembership: Flow<UserMembershipDto?> = context.membershipDataStore.data.map { prefs ->
        val name = prefs[ACTIVE_PLAN_NAME]
        val expiry = prefs[EXPIRY_DATE]
        val discount = prefs[DISCOUNT_PERCENTAGE] ?: 0

        if (name.isNullOrBlank() || expiry.isNullOrBlank()) {
            null
        } else {
            UserMembershipDto(
                name = name,
                start_date = "",
                end_date = expiry,
                discount_percent = discount
            )
        }
    }

    suspend fun calculateDiscount(total: Double): Double {
        val prefs = context.membershipDataStore.data.first()
        val discountPct = prefs[DISCOUNT_PERCENTAGE] ?: 0
        return (total * discountPct) / 100.0
    }

    suspend fun isFreeDeliveryEligible(): Boolean {
        val prefs = context.membershipDataStore.data.first()
        return prefs[FREE_DELIVERY] ?: false
    }

    suspend fun clearMembershipCache() {
        context.membershipDataStore.edit { prefs ->
            prefs.clear()
        }
    }

    suspend fun refreshMembershipState(userId: Int) {
        try {
            val response = NetworkClient.membershipApi.getMembership(userId)
            val current = response.currentPlan
            
            if (current != null) {
                val activePlanDetail = response.availablePlans.find { it.name == current.name }
                val freeDelivery = activePlanDetail?.free_delivery ?: false
                val discountPct = activePlanDetail?.discount_percent ?: current.discount_percent

                context.membershipDataStore.edit { prefs ->
                    prefs[ACTIVE_PLAN_NAME] = current.name
                    prefs[EXPIRY_DATE] = current.end_date
                    prefs[DISCOUNT_PERCENTAGE] = discountPct
                    prefs[FREE_DELIVERY] = freeDelivery
                }
            } else {
                clearMembershipCache()
            }
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
}
