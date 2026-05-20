package com.scanngo.models

data class StoreItem(
    val id: Int,
    val name: String,
    val area: String,
    val distance: String,
    val rating: String,
    val closingTime: String,
    val isOpen: Boolean = true,
    val tags: List<String> = listOf("Grocery", "Fresh")
)
