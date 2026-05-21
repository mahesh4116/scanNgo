package com.scanngo.network

import com.scanngo.BuildConfig
import com.scanngo.data.SessionManager
import com.scanngo.network.dto.RefreshRequest
import okhttp3.*
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.io.IOException
import kotlinx.coroutines.runBlocking

object ApiClient {

    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }

    // Client for unauthenticated calls (Login, Signup, Refresh)
    private val unauthenticatedClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .build()

    private val unauthenticatedRetrofit = Retrofit.Builder()
        .baseUrl(BuildConfig.BASE_URL)
        .client(unauthenticatedClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    val authService: ApiService = unauthenticatedRetrofit.create(ApiService::class.java)

    // Client for authenticated calls
    private val authenticatedClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .addInterceptor(AuthInterceptor())
        .authenticator(TokenAuthenticator())
        .build()

    private val authenticatedRetrofit = Retrofit.Builder()
        .baseUrl(BuildConfig.BASE_URL)
        .client(authenticatedClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    val apiService: ApiService = authenticatedRetrofit.create(ApiService::class.java)

    // Interceptor to add Bearer Token
    private class AuthInterceptor : Interceptor {
        override fun intercept(chain: Interceptor.Chain): Response {
            val token = SessionManager.getAccessToken()
            val requestBuilder = chain.request().newBuilder()
            if (token != null) {
                requestBuilder.addHeader("Authorization", "Bearer $token")
            }
            return chain.proceed(requestBuilder.build())
        }
    }

    // Authenticator to refresh token on 401
    private class TokenAuthenticator : Authenticator {
        override fun authenticate(route: Route?, response: Response): Request? {
            // Guard: check if we already tried to authenticate this request (prevent infinite loop)
            if (response.responseCount() > 2) {
                return null
            }

            val refreshToken = SessionManager.getRefreshToken() ?: return null

            synchronized(this) {
                // Read current token again in case another thread already refreshed it
                val currentToken = SessionManager.getAccessToken()
                val requestHeaderToken = response.request.header("Authorization")
                
                // If token in preferences is already different from request token, just retry with the new one
                if (currentToken != null && "Bearer $currentToken" != requestHeaderToken) {
                    return response.request.newBuilder()
                        .header("Authorization", "Bearer $currentToken")
                        .build()
                }

                // Otherwise call refresh endpoint synchronously
                try {
                    val refreshResponse = runBlocking {
                        authService.refresh(RefreshRequest(refreshToken))
                    }
                    if (refreshResponse.isSuccessful) {
                        val tokenResponse = refreshResponse.body()
                        if (tokenResponse != null) {
                            // Save new tokens
                            runBlocking {
                                SessionManager.saveSession(
                                    accessToken = tokenResponse.access_token,
                                    refreshToken = tokenResponse.refresh_token,
                                    userId = tokenResponse.user_id,
                                    fullName = tokenResponse.full_name,
                                    role = tokenResponse.role
                                )
                            }
                            return response.request.newBuilder()
                                .header("Authorization", "Bearer ${tokenResponse.access_token}")
                                .build()
                        }
                    } else {
                        // Refresh failed (e.g. refresh token expired) -> log out
                        runBlocking {
                            SessionManager.clearSession()
                        }
                    }
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }

            return null
        }

        private fun Response.responseCount(): Int {
            var result = 1
            var priorResponse = priorResponse
            while (priorResponse != null) {
                result++
                priorResponse = priorResponse.priorResponse
            }
            return result
        }
    }
}
