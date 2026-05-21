package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.OrderResponse
import com.scanngo.network.dto.PlaceOrderRequest

class OrderRepository {

    suspend fun placeOrder(storeId: String, paymentMethod: String, loyaltyPointsToRedeem: Int = 0): Result<OrderResponse> {
        return try {
            val response = ApiClient.apiService.placeOrder(
                PlaceOrderRequest(
                    store_id = storeId,
                    payment_method = paymentMethod,
                    loyalty_points_to_redeem = loyaltyPointsToRedeem
                )
            )
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to place order"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getOrderHistory(): Result<List<OrderResponse>> {
        return try {
            val response = ApiClient.apiService.getOrderHistory()
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to fetch order history"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
