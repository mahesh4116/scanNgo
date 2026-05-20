package com.scanngo.models

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "cart_items")
data class CartEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val productId: Int,
    val productName: String,
    val productPrice: Double,
    val productImage: Int,
    val productCategory: String,
    val productBarcode: String,
    var quantity: Int,
    val storeId: String,
    val storeName: String,
    val timestamp: Long
)
