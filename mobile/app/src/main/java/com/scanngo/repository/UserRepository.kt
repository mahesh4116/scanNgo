package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.UserResponse

class UserRepository {

    suspend fun getProfile(): Result<UserResponse> {
        return try {
            val response = ApiClient.apiService.getProfile()
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to get profile"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
