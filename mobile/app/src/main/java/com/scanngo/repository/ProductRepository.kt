package com.scanngo.repository

import com.scanngo.network.ApiClient
import com.scanngo.network.dto.ProductResponse

class ProductRepository {

    suspend fun scanBarcode(barcode: String, storeId: String): Result<ProductResponse> {
        return try {
            val response = ApiClient.apiService.scanBarcode(barcode, storeId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Product not found or error occurred"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getProducts(storeId: String): Result<List<ProductResponse>> {
        return try {
            val response = ApiClient.apiService.getProducts(storeId)
            if (response.isSuccessful && response.body() != null) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Failed to fetch products"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
