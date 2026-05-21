package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.LoyaltyHistoryItem
import com.scanngo.network.dto.LoyaltyPointsResponse

class LoyaltyRepository {

    suspend fun getPoints(): Result<LoyaltyPointsResponse> {
        return try {
            val response = ApiClient.apiService.getLoyaltyPoints()
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to get loyalty points"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getHistory(): Result<List<LoyaltyHistoryItem>> {
        return try {
            val response = ApiClient.apiService.getLoyaltyHistory()
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to get loyalty points history"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
