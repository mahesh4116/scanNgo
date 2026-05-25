package com.scanngo.network

import com.scanngo.network.dto.*
import retrofit2.Response
import retrofit2.http.*

interface ApiService {

    // ── Auth ─────────────────────────────────────────────────────────────────
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): Response<TokenResponse>

    @POST("auth/signup")
    suspend fun signup(@Body request: SignupRequest): Response<TokenResponse>

    @POST("auth/refresh")
    suspend fun refresh(@Body request: RefreshRequest): Response<TokenResponse>

    // ── Users ────────────────────────────────────────────────────────────────
    @GET("users/me")
    suspend fun getProfile(): Response<UserResponse>

    // ── Stores ───────────────────────────────────────────────────────────────
    @GET("stores/")
    suspend fun getAllStores(): Response<List<StoreResponse>>

    @GET("stores/nearest")
    suspend fun getNearestStores(
        @Query("lat") latitude: Double,
        @Query("lng") longitude: Double
    ): Response<List<StoreResponse>>

    @GET("stores/nearby")
    suspend fun getNearbyStores(
        @Query("lat") latitude: Double,
        @Query("lng") longitude: Double,
        @Query("radius_km") radiusKm: Double = 50.0
    ): Response<List<StoreResponse>>

    // ── Products ─────────────────────────────────────────────────────────────
    @GET("products/scan/{barcode}")
    suspend fun scanBarcode(
        @Path("barcode") barcode: String,
        @Query("store_id") storeId: String
    ): Response<ProductResponse>

    @GET("products/")
    suspend fun getProducts(
        @Query("store_id") storeId: String
    ): Response<List<ProductResponse>>

    // ── Cart ─────────────────────────────────────────────────────────────────
    @GET("cart/{store_id}")
    suspend fun getCart(
        @Path("store_id") storeId: String
    ): Response<CartSummaryResponse>

    @POST("cart/add")
    suspend fun addToCart(
        @Body request: AddToCartRequest
    ): Response<CartSummaryResponse>

    @PUT("cart/item/{id}")
    suspend fun updateCartItem(
        @Path("id") itemId: String,
        @Body request: UpdateCartRequest
    ): Response<CartSummaryResponse>

    @DELETE("cart/item/{id}")
    suspend fun deleteCartItem(
        @Path("id") itemId: String
    ): Response<CartSummaryResponse>

    @DELETE("cart/clear/{store_id}")
    suspend fun clearCart(
        @Path("store_id") storeId: String
    ): Response<CartSummaryResponse>

    // ── Orders ───────────────────────────────────────────────────────────────
    @POST("orders/place")
    suspend fun placeOrder(
        @Body request: PlaceOrderRequest
    ): Response<OrderResponse>

    @GET("orders/history")
    suspend fun getOrderHistory(): Response<List<OrderResponse>>

    // ── Loyalty ──────────────────────────────────────────────────────────────
    @GET("loyalty/points")
    suspend fun getLoyaltyPoints(): Response<LoyaltyPointsResponse>

    @GET("loyalty/history")
    suspend fun getLoyaltyHistory(): Response<List<LoyaltyHistoryItem>>

    // ── AI Assistant ─────────────────────────────────────────────────────────
    @POST("ai/chat")
    suspend fun chatWithAi(
        @Body request: AiChatRequest
    ): Response<AiChatResponse>

    // ── Merchant / Store Owner Portal ────────────────────────────────────────
    @GET("merchant/store")
    suspend fun getMerchantStore(): Response<StoreResponse>

    @GET("merchant/products")
    suspend fun getMerchantProducts(): Response<List<ProductResponse>>

    @POST("merchant/products")
    suspend fun addMerchantProduct(
        @Body request: ProductCreateRequest
    ): Response<ProductResponse>

    @GET("merchant/products/lookup/{barcode}")
    suspend fun lookupMerchantProduct(
        @Path("barcode") barcode: String
    ): Response<ProductLookupResponse>

    @PUT("merchant/products/{product_id}/stock")
    suspend fun updateMerchantStock(
        @Path("product_id") productId: String,
        @Query("quantity") quantity: Int
    ): Response<okhttp3.ResponseBody> // Returns simple status message/object or Unit

}
