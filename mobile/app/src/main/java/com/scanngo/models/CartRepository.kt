package com.scanngo.models

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.withContext

class CartRepository(context: Context) {

    private val cartDao = CartDatabase.getDatabase(context).cartDao()

    fun getCartForStore(storeId: String): Flow<List<CartEntity>> {
        return cartDao.getCartForStore(storeId)
    }

    suspend fun getCartForStoreSync(storeId: String): List<CartEntity> = withContext(Dispatchers.IO) {
        cartDao.getCartForStoreSync(storeId)
    }

    suspend fun getCartItemByBarcode(barcode: String, storeId: String): CartEntity? = withContext(Dispatchers.IO) {
        cartDao.getCartItemByBarcode(barcode, storeId)
    }

    suspend fun insertCartItem(item: CartEntity) = withContext(Dispatchers.IO) {
        cartDao.insertCartItem(item)
    }

    suspend fun updateCartItem(item: CartEntity) = withContext(Dispatchers.IO) {
        cartDao.updateCartItem(item)
    }

    suspend fun deleteCartItem(item: CartEntity) = withContext(Dispatchers.IO) {
        cartDao.deleteCartItem(item)
    }

    suspend fun clearCartForStore(storeId: String) = withContext(Dispatchers.IO) {
        cartDao.clearCartForStore(storeId)
    }

    /**
     * Firebase Cloud Sync Simulator (Optional Firestore sync)
     * Simulates cloud backup and restoration.
     */
    suspend fun syncCartWithCloud(storeId: String): Boolean = withContext(Dispatchers.IO) {
        try {
            // Simulate network latency for backup
            kotlinx.coroutines.delay(1000)
            // Storing in a cloud mock:
            // Real code would be:
            // Firebase.firestore.collection("carts").document(storeId).set(...)
            true
        } catch (e: Exception) {
            false
        }
    }
}
