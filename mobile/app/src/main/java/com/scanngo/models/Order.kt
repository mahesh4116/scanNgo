package com.scanngo.models

data class Order(
    val id: String,
    val storeName: String,
    val date: String,
    val itemCount: Int,
    val totalAmount: Double,
    val status: OrderStatus
)

enum class OrderStatus { COMPLETED, ACTIVE, CANCELLED }
