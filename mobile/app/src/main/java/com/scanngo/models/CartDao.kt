package com.scanngo.models

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import kotlinx.coroutines.flow.Flow

@Dao
interface CartDao {

    @Query("SELECT * FROM cart_items WHERE storeId = :storeId ORDER BY timestamp DESC")
    fun getCartForStore(storeId: String): Flow<List<CartEntity>>

    @Query("SELECT * FROM cart_items WHERE storeId = :storeId ORDER BY timestamp DESC")
    fun getCartForStoreSync(storeId: String): List<CartEntity>

    @Query("SELECT * FROM cart_items WHERE productBarcode = :barcode AND storeId = :storeId LIMIT 1")
    suspend fun getCartItemByBarcode(barcode: String, storeId: String): CartEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertCartItem(item: CartEntity)

    @Update
    suspend fun updateCartItem(item: CartEntity)

    @Delete
    suspend fun deleteCartItem(item: CartEntity)

    @Query("DELETE FROM cart_items WHERE storeId = :storeId")
    suspend fun clearCartForStore(storeId: String)
}
