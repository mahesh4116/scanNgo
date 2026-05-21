package com.scanngo.models

data class Product(
    val id: String,
    val name: String,
    val price: Double,
    val imageUrl: String = "" // In a real app this would be a URL or Drawable res ID
)
