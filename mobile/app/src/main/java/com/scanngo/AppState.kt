package com.scanngo

import com.scanngo.models.StoreItem
import com.scanngo.models.Order

object AppState {
    var selectedStore: StoreItem? = null
    val ordersList: MutableList<Order> = mutableListOf()
}
