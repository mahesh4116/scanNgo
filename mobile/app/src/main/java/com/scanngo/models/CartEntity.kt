package com.scanngo.models

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "cart_items")
data class CartEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val productId: String,
    val productName: String,
    val productPrice: Double,
    val productImage: String?,
    val productCategory: String,
    val productBarcode: String,
    var quantity: Int,
    val storeId: String,
    val storeName: String,
    val timestamp: Long,
    var cartItemId: String? = null
)
