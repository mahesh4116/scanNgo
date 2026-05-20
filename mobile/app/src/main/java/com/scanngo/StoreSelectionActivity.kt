package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.adapters.StoreAdapter
import com.scanngo.models.CartRepository
import com.scanngo.models.StoreItem
import kotlinx.coroutines.launch

class StoreSelectionActivity : AppCompatActivity() {

    private val stores = listOf(
        StoreItem(1, "DMart, Indiranagar",    "Indiranagar", "450 m away", "4.8", "10:30 PM", true,  listOf("Grocery","Fresh","Electronics")),
        StoreItem(2, "Big Bazaar, CMH Road",  "CMH Road",    "1.2 km away", "4.5", "10:00 PM", true,  listOf("Grocery","Fresh","Electronics")),
        StoreItem(3, "Reliance Fresh, Domlur","Domlur",      "2.1 km away", "4.3", "9:30 PM",  true,  listOf("Grocery","Fresh"))
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_store_selection)

        val rv = findViewById<RecyclerView>(R.id.rvStores)
        rv.layoutManager = LinearLayoutManager(this)
        rv.adapter = StoreAdapter(stores) { selected ->
            val currentStore = AppState.selectedStore
            if (currentStore != null && currentStore.id != selected.id) {
                // Check if current store cart is not empty
                lifecycleScope.launch {
                    val repository = CartRepository(this@StoreSelectionActivity)
                    val currentCartItems = repository.getCartForStoreSync(currentStore.id.toString())
                    if (currentCartItems.isNotEmpty()) {
                        AlertDialog.Builder(this@StoreSelectionActivity)
                            .setTitle("Change Store?")
                            .setMessage("Changing store will clear your current cart.")
                            .setPositiveButton("Continue") { _, _ ->
                                lifecycleScope.launch {
                                    repository.clearCartForStore(currentStore.id.toString())
                                    AppState.selectedStore = selected
                                    Toast.makeText(this@StoreSelectionActivity, "Store changed to ${selected.name}", Toast.LENGTH_SHORT).show()
                                    finish()
                                }
                            }
                            .setNegativeButton("Cancel") { dialog, _ ->
                                dialog.dismiss()
                            }
                            .show()
                    } else {
                        AppState.selectedStore = selected
                        finish()
                    }
                }
            } else {
                AppState.selectedStore = selected
                finish()
            }
        }

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        findViewById<TextView>(R.id.btnContinueShopping).setOnClickListener {
            startActivity(Intent(this, ScanActivity::class.java))
            finish()
        }
    }
}

/** Simple in-memory app state holder */
object AppState {
    var selectedStore: com.scanngo.models.StoreItem? = null
    val cartItems = mutableListOf<com.scanngo.models.CartItem>() // Compatibility stub
    val ordersList = mutableListOf<com.scanngo.models.Order>(
        com.scanngo.models.Order("SNG-4892", "DMart, Indiranagar",   "20 May 2026", 5, 160.0, com.scanngo.models.OrderStatus.COMPLETED),
        com.scanngo.models.Order("SNG-4756", "Big Bazaar, CMH Road", "18 May 2026", 3, 220.0, com.scanngo.models.OrderStatus.COMPLETED),
        com.scanngo.models.Order("SNG-4621", "DMart, Indiranagar",   "15 May 2026", 2,  85.0, com.scanngo.models.OrderStatus.COMPLETED),
        com.scanngo.models.Order("SNG-4510", "Reliance Fresh",       "10 May 2026", 4,   0.0, com.scanngo.models.OrderStatus.CANCELLED)
    )
}
