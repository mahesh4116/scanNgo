package com.scanngo.models

data class CartItem(
    val id: Int,
    val name: String,
    val weight: String,
    val unitPrice: Double,
    var quantity: Int = 1
) {
    val totalPrice: Double get() = unitPrice * quantity
}
