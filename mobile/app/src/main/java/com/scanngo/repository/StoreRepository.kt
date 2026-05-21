package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.StoreResponse

class StoreRepository {

    suspend fun getAllStores(): Result<List<StoreResponse>> {
        return try {
            val response = ApiClient.apiService.getAllStores()
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to fetch stores"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getNearestStores(latitude: Double, longitude: Double): Result<List<StoreResponse>> {
        return try {
            val response = ApiClient.apiService.getNearestStores(latitude, longitude)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to fetch nearest stores"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getNearbyStores(latitude: Double, longitude: Double): Result<List<StoreResponse>> {
        return try {
            val response = ApiClient.apiService.getNearbyStores(latitude, longitude)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to fetch nearby stores"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
