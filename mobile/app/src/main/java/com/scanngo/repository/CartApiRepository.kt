package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.AddToCartRequest
import com.scanngo.network.dto.CartSummaryResponse
import com.scanngo.network.dto.UpdateCartRequest

class CartApiRepository {

    suspend fun getCart(storeId: String): Result<CartSummaryResponse> {
        return try {
            val response = ApiClient.apiService.getCart(storeId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to get cart"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun addItem(productId: String, storeId: String, quantity: Int): Result<CartSummaryResponse> {
        return try {
            val response = ApiClient.apiService.addToCart(AddToCartRequest(productId, storeId, quantity))
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to add item to cart"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun updateItem(itemId: String, quantity: Int): Result<CartSummaryResponse> {
        return try {
            val response = ApiClient.apiService.updateCartItem(itemId, UpdateCartRequest(quantity))
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to update item"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun removeItem(itemId: String): Result<CartSummaryResponse> {
        return try {
            val response = ApiClient.apiService.deleteCartItem(itemId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to remove item"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun clearCart(storeId: String): Result<CartSummaryResponse> {
        return try {
            val response = ApiClient.apiService.clearCart(storeId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to clear cart"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
