package com.scanngo.network.dto

// ── Auth DTOs ────────────────────────────────────────────────────────────────
data class LoginRequest(
    val phone: String,
    val password: String
)

data class SignupRequest(
    val full_name: String,
    val email: String? = null,
    val phone: String,
    val password: String,
    val role: String = "customer",
    val store_name: String? = null,
    val address: String? = null,
    val city: String? = null,
    val pincode: String? = null
)

data class TokenResponse(
    val access_token: String,
    val refresh_token: String,
    val token_type: String,
    val user_id: String,
    val full_name: String,
    val role: String
)

data class RefreshRequest(
    val refresh_token: String
)

// ── User DTOs ────────────────────────────────────────────────────────────────
data class UserResponse(
    val id: String,
    val full_name: String,
    val email: String,
    val phone: String,
    val profile_image: String?,
    val loyalty_points: Int,
    val wallet_balance: Double,
    val is_verified: Boolean,
    val created_at: String
)

// ── Store DTOs ───────────────────────────────────────────────────────────────
data class StoreResponse(
    val id: String,
    val store_name: String,
    val address: String,
    val city: String,
    val latitude: Double,
    val longitude: Double,
    val opening_time: String,
    val closing_time: String,
    val store_image: String?,
    val status: String,
    val distance_km: Double?
)

// ── Product DTOs ─────────────────────────────────────────────────────────────
data class ProductResponse(
    val id: String,
    val barcode: String,
    val product_name: String,
    val category: String,
    val brand: String?,
    val description: String?,
    val price: Double,
    val mrp: Double,
    val stock_quantity: Int,
    val product_image: String?,
    val gst_percentage: Double,
    val store_id: String
)

// ── Cart DTOs ────────────────────────────────────────────────────────────────
data class AddToCartRequest(
    val product_id: String,
    val store_id: String,
    val quantity: Int
)

data class UpdateCartRequest(
    val quantity: Int
)

data class CartItemResponse(
    val id: String,
    val product_id: String,
    val product_name: String,
    val product_image: String?,
    val quantity: Int,
    val unit_price: Double,
    val total_price: Double
)

data class CartSummaryResponse(
    val items: List<CartItemResponse>,
    val subtotal: Double,
    val gst_total: Double,
    val discount: Double,
    val final_total: Double,
    val item_count: Int
)

// ── Order DTOs ───────────────────────────────────────────────────────────────
data class PlaceOrderRequest(
    val store_id: String,
    val payment_method: String,
    val payment_reference: String? = null,
    val loyalty_points_to_redeem: Int = 0
)

data class OrderItemResponse(
    val product_name: String,
    val barcode: String,
    val quantity: Int,
    val unit_price: Double,
    val line_total: Double
)

data class OrderResponse(
    val id: String,
    val order_number: String,
    val store_id: String,
    val subtotal: Double,
    val gst_amount: Double,
    val discount_amount: Double,
    val order_total: Double,
    val payment_status: String,
    val payment_method: String?,
    val order_status: String,
    val qr_code: String?,
    val items: List<OrderItemResponse>,
    val loyalty_points_earned: Int,
    val created_at: String
)

// ── Loyalty DTOs ─────────────────────────────────────────────────────────────
data class LoyaltyTransactionResponse(
    val id: String,
    val transaction_type: String,
    val points: Int,
    val balance_after: Int,
    val description: String,
    val created_at: String,
    val order_id: String?
)

// ── AI DTOs ──────────────────────────────────────────────────────────────────
data class AiChatRequest(
    val message: String,
    val session_id: String? = null
)

data class AiChatResponse(
    val response: String,
    val session_id: String,
    val intent: String?
)

// ── Loyalty Points DTOs ───────────────────────────────────────────────────────
data class LoyaltyPointsResponse(
    val loyalty_points: Int,
    val rupee_value: Double,
    val message: String
)

data class LoyaltyHistoryItem(
    val type: String,
    val points: Int,
    val balance_after: Int,
    val description: String,
    val created_at: String
)

data class ProductCreateRequest(
    val barcode: String,
    val product_name: String,
    val category: String,
    val brand: String? = null,
    val description: String? = null,
    val price: Double,
    val mrp: Double,
    val stock_quantity: Int = 0,
    val gst_percentage: Double = 18.0,
    val store_id: String? = null
)

data class ProductLookupResponse(
    val product_name: String,
    val category: String,
    val brand: String? = null,
    val description: String? = null,
    val price: Double? = null,
    val mrp: Double? = null
)



