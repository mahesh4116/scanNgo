package com.scanngo

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.viewModelScope
import com.scanngo.models.CartEntity
import com.scanngo.models.CartRepository
import com.scanngo.repository.CartApiRepository
import com.scanngo.repository.ProductRepository
import kotlinx.coroutines.launch

data class DummyProduct(
    val id: String,
    val barcode: String,
    val name: String,
    val price: Double,
    val weight: String,
    val category: String,
    val imageUrl: String?
)

class ScanViewModel(application: Application) : AndroidViewModel(application) {

    private val localCartRepository = CartRepository(application)
    private val productRepository = ProductRepository()
    private val cartApiRepository = CartApiRepository()

    private val _scannedProduct = MutableLiveData<DummyProduct?>()
    val scannedProduct: LiveData<DummyProduct?> = _scannedProduct

    private val _scanError = MutableLiveData<String?>()
    val scanError: LiveData<String?> = _scanError

    private val _cartAdditionSuccess = MutableLiveData<String?>()
    val cartAdditionSuccess: LiveData<String?> = _cartAdditionSuccess

    fun onBarcodeScanned(barcode: String) {
        val store = AppState.selectedStore
        if (store == null) {
            _scanError.postValue("Please select a store first")
            return
        }

        viewModelScope.launch {
            val result = productRepository.scanBarcode(barcode, store.id)
            if (result.isSuccess && result.getOrNull() != null) {
                val apiProduct = result.getOrNull()!!
                val mappedProduct = DummyProduct(
                    id = apiProduct.id,
                    barcode = apiProduct.barcode,
                    name = apiProduct.product_name,
                    price = apiProduct.price,
                    weight = apiProduct.description ?: "Item",
                    category = apiProduct.category,
                    imageUrl = apiProduct.product_image
                )
                _scannedProduct.postValue(mappedProduct)
            } else {
                _scanError.postValue("Product not available in this store")
            }
        }
    }

    fun addToCart(product: DummyProduct, quantity: Int) {
        val store = AppState.selectedStore ?: return
        viewModelScope.launch {
            // 1. Sync with API Backend Cart
            val result = cartApiRepository.addItem(
                productId = product.id,
                storeId = store.id,
                quantity = quantity
            )

            val backendCartItemId = if (result.isSuccess) {
                val summary = result.getOrNull()
                summary?.items?.find { it.product_id == product.id }?.id
            } else {
                null
            }

            // 2. Insert/Update local Room DB for offline cache support
            val existingItem = localCartRepository.getCartItemByBarcode(product.barcode, store.id)
            if (existingItem != null) {
                existingItem.quantity += quantity
                if (backendCartItemId != null) {
                    existingItem.cartItemId = backendCartItemId
                }
                localCartRepository.updateCartItem(existingItem)
            } else {
                val newItem = CartEntity(
                    productId = product.id,
                    productName = product.name,
                    productPrice = product.price,
                    productImage = product.imageUrl,
                    productCategory = product.category,
                    productBarcode = product.barcode,
                    quantity = quantity,
                    storeId = store.id,
                    storeName = store.name,
                    timestamp = System.currentTimeMillis(),
                    cartItemId = backendCartItemId
                )
                localCartRepository.insertCartItem(newItem)
            }

            _cartAdditionSuccess.postValue("${product.name} ($quantity) added to cart!")
            _scannedProduct.postValue(null) // Reset popup state
        }
    }

    fun clearProduct() {
        _scannedProduct.postValue(null)
    }

    fun clearError() {
        _scanError.postValue(null)
    }

    fun clearCartSuccess() {
        _cartAdditionSuccess.postValue(null)
    }
}
