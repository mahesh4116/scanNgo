package com.scanngo

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.viewModelScope
import com.scanngo.models.CartEntity
import com.scanngo.models.CartRepository
import kotlinx.coroutines.launch

data class DummyProduct(
    val barcode: String,
    val name: String,
    val price: Double,
    val weight: String,
    val category: String,
    val imageResId: Int
)

class ScanViewModel(application: Application) : AndroidViewModel(application) {

    private val repository = CartRepository(application)

    private val _scannedProduct = MutableLiveData<DummyProduct?>()
    val scannedProduct: LiveData<DummyProduct?> = _scannedProduct

    private val _scanError = MutableLiveData<String?>()
    val scanError: LiveData<String?> = _scanError

    private val _cartAdditionSuccess = MutableLiveData<String?>()
    val cartAdditionSuccess: LiveData<String?> = _cartAdditionSuccess

    // Local product mapping
    private val productMap = mapOf(
        "8901030865701" to DummyProduct("8901030865701", "Coca Cola 600ml", 42.0, "600ml", "Beverages", R.drawable.img_hero_poster),
        "8901491101634" to DummyProduct("8901491101634", "Lays Classic Chips", 20.0, "200g", "Snacks", R.drawable.img_hero_poster),
        "8901262010015" to DummyProduct("8901262010015", "Amul Taaza Milk 1L", 60.0, "1L Packet", "Dairy", R.drawable.img_hero_poster),
        "8901725132274" to DummyProduct("8901725132274", "Tata Salt 1kg", 18.0, "1kg", "Grocery", R.drawable.img_hero_poster)
    )

    fun onBarcodeScanned(barcode: String) {
        val product = productMap[barcode]
        if (product != null) {
            _scannedProduct.postValue(product)
        } else {
            _scanError.postValue("Product not available in selected store")
        }
    }

    fun addToCart(product: DummyProduct, quantity: Int) {
        val store = AppState.selectedStore ?: return
        viewModelScope.launch {
            val existingItem = repository.getCartItemByBarcode(product.barcode, store.id.toString())
            if (existingItem != null) {
                existingItem.quantity += quantity
                repository.updateCartItem(existingItem)
            } else {
                val newItem = CartEntity(
                    productId = product.barcode.hashCode(),
                    productName = product.name,
                    productPrice = product.price,
                    productImage = product.imageResId,
                    productCategory = product.category,
                    productBarcode = product.barcode,
                    quantity = quantity,
                    storeId = store.id.toString(),
                    storeName = store.name,
                    timestamp = System.currentTimeMillis()
                )
                repository.insertCartItem(newItem)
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
