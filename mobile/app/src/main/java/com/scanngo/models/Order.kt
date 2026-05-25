package com.scanngo.models

data class Order(
    val id: String,
    val storeName: String,
    val date: String,
    val itemCount: Int,
    val totalAmount: Double,
    val status: OrderStatus,
    val discountAmount: Double = 0.0,
    val qrCode: String? = null
)

enum class OrderStatus { COMPLETED, ACTIVE, CANCELLED }
