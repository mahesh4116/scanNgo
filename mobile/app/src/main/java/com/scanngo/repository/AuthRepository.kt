package com.scanngo.repository

import com.scanngo.data.SessionManager
import com.scanngo.network.ApiClient
import com.scanngo.network.dto.LoginRequest
import com.scanngo.network.dto.SignupRequest
import com.scanngo.network.dto.TokenResponse

class AuthRepository {

    suspend fun login(phone: String, password: String): Result<TokenResponse> {
        return try {
            val response = ApiClient.authService.login(LoginRequest(phone, password))
            if (response.isSuccessful && response.body() != null) {
                val tokenResponse = response.body()!!
                SessionManager.saveSession(
                    accessToken = tokenResponse.access_token,
                    refreshToken = tokenResponse.refresh_token,
                    userId = tokenResponse.user_id,
                    fullName = tokenResponse.full_name,
                    role = tokenResponse.role
                )
                Result.success(tokenResponse)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Login failed"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun signup(
        name: String,
        email: String? = null,
        phone: String,
        password: String,
        role: String = "customer",
        storeName: String? = null,
        address: String? = null,
        city: String? = null,
        pincode: String? = null
    ): Result<TokenResponse> {
        return try {
            val response = ApiClient.authService.signup(
                SignupRequest(
                    full_name = name,
                    email = email,
                    phone = phone,
                    password = password,
                    role = role,
                    store_name = storeName,
                    address = address,
                    city = city,
                    pincode = pincode
                )
            )
            if (response.isSuccessful && response.body() != null) {
                val tokenResponse = response.body()!!
                SessionManager.saveSession(
                    accessToken = tokenResponse.access_token,
                    refreshToken = tokenResponse.refresh_token,
                    userId = tokenResponse.user_id,
                    fullName = tokenResponse.full_name,
                    role = tokenResponse.role
                )
                Result.success(tokenResponse)
            } else {
                Result.failure(Exception(response.errorBody()?.string() ?: "Signup failed"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun logout() {
        SessionManager.clearSession()
    }
}
