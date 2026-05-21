package com.scanngo

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.viewModelScope
import com.scanngo.models.CartEntity
import com.scanngo.models.CartRepository
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

class CartViewModel(application: Application) : AndroidViewModel(application) {

    private val repository = CartRepository(application)
    private val cartApiRepository = com.scanngo.repository.CartApiRepository()

    private val _cartItems = MutableLiveData<List<CartEntity>>()
    val cartItems: LiveData<List<CartEntity>> = _cartItems

    private val _subtotal = MutableLiveData<Double>()
    val subtotal: LiveData<Double> = _subtotal

    private val _gst = MutableLiveData<Double>()
    val gst: LiveData<Double> = _gst

    private val _discount = MutableLiveData<Double>()
    val discount: LiveData<Double> = _discount

    private val _finalTotal = MutableLiveData<Double>()
    val finalTotal: LiveData<Double> = _finalTotal

    private val _cloudSyncStatus = MutableLiveData<String?>()
    val cloudSyncStatus: LiveData<String?> = _cloudSyncStatus

    private var lastDeletedItem: CartEntity? = null

    init {
        loadCart()
    }

    fun loadCart() {
        val store = AppState.selectedStore
        if (store != null) {
            viewModelScope.launch {
                repository.getCartForStore(store.id.toString()).collectLatest { items ->
                    _cartItems.postValue(items)
                    calculateTotals(items)
                }
            }
        } else {
            _cartItems.postValue(emptyList())
            calculateTotals(emptyList())
        }
    }

    private fun calculateTotals(items: List<CartEntity>) {
        val sum = items.sumOf { it.productPrice * it.quantity }
        val tax = sum * 0.18 // 18% GST
        val disc = sum * 0.10 // 10% Discount
        val finalVal = sum + tax - disc

        _subtotal.postValue(sum)
        _gst.postValue(tax)
        _discount.postValue(disc)
        _finalTotal.postValue(finalVal)
    }

    fun updateQuantity(item: CartEntity, newQty: Int) {
        viewModelScope.launch {
            if (newQty > 0) {
                item.quantity = newQty
                repository.updateCartItem(item)

                item.cartItemId?.let { cartItemId ->
                    cartApiRepository.updateItem(cartItemId, newQty)
                }
            }
        }
    }

    fun deleteItem(item: CartEntity) {
        viewModelScope.launch {
            lastDeletedItem = item.copy()
            repository.deleteCartItem(item)

            item.cartItemId?.let { cartItemId ->
                cartApiRepository.removeItem(cartItemId)
            }
        }
    }

    fun undoDelete() {
        val itemToRestore = lastDeletedItem
        if (itemToRestore != null) {
            viewModelScope.launch {
                val store = AppState.selectedStore
                if (store != null) {
                    val result = cartApiRepository.addItem(
                        productId = itemToRestore.productId,
                        storeId = store.id,
                        quantity = itemToRestore.quantity
                    )
                    if (result.isSuccess) {
                        val summary = result.getOrNull()
                        itemToRestore.cartItemId = summary?.items?.find { it.product_id == itemToRestore.productId }?.id
                    }
                }
                repository.insertCartItem(itemToRestore)
                lastDeletedItem = null
            }
        }
    }

    fun clearCartForCurrentStore() {
        val store = AppState.selectedStore
        if (store != null) {
            viewModelScope.launch {
                repository.clearCartForStore(store.id.toString())
            }
        }
    }

    fun backupCartToCloud() {
        val store = AppState.selectedStore ?: return
        _cloudSyncStatus.postValue("Syncing with cloud...")
        viewModelScope.launch {
            val success = repository.syncCartWithCloud(store.id.toString())
            if (success) {
                _cloudSyncStatus.postValue("Backup successful!")
            } else {
                _cloudSyncStatus.postValue("Sync failed. Stored locally.")
            }
        }
    }

    fun clearCloudStatus() {
        _cloudSyncStatus.postValue(null)
    }
}
