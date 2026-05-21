package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.view.MotionEvent
import android.view.View
import android.widget.LinearLayout
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.widget.AppCompatButton
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.adapters.ProductAdapter
import com.scanngo.models.Product
import androidx.lifecycle.lifecycleScope
import com.scanngo.data.SessionManager
import com.scanngo.repository.ProductRepository
import com.scanngo.repository.UserRepository
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

class MainActivity : AppCompatActivity() {

    private val userRepository = UserRepository()
    private val productRepository = ProductRepository()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        setupRecyclerView()
        setupClickListeners()
        observeSession()
    }

    private fun setupRecyclerView() {
        val recyclerView = findViewById<RecyclerView>(R.id.rvRecommended)
        recyclerView.layoutManager = LinearLayoutManager(this, LinearLayoutManager.HORIZONTAL, false)
        setupDummyProducts()
    }

    private fun setupDummyProducts() {
        val recyclerView = findViewById<RecyclerView>(R.id.rvRecommended)
        val dummyProducts = listOf(
            Product("1", "Lays Classic", 20.00),
            Product("2", "Coca Cola 600ml", 42.00),
            Product("3", "Amul Taaza Milk 1L", 60.00),
            Product("4", "Britannia Wheat Bread", 30.00),
            Product("5", "Tata Salt 1kg", 18.00)
        )
        recyclerView.adapter = ProductAdapter(dummyProducts)
    }

    private fun observeSession() {
        lifecycleScope.launch {
            SessionManager.fullNameFlow.collectLatest { name ->
                val greeting = if (!name.isNullOrBlank()) "Hello, $name! 👋" else "Hello! 👋"
                findViewById<android.widget.TextView>(R.id.tvHomeGreeting).text = greeting
            }
        }
    }

    private fun loadUserProfile() {
        lifecycleScope.launch {
            val result = userRepository.getProfile()
            if (result.isSuccess) {
                val profile = result.getOrNull()
                if (profile != null) {
                    findViewById<android.widget.TextView>(R.id.tvHomeWalletBalance).text = String.format("₹%.2f", profile.wallet_balance)
                    findViewById<android.widget.TextView>(R.id.tvHomeLoyaltyPoints).text = "${profile.loyalty_points} pts"
                }
            }
        }
    }

    private fun loadRecommendedProducts(storeId: String) {
        lifecycleScope.launch {
            val result = productRepository.getProducts(storeId)
            if (result.isSuccess) {
                val products = result.getOrNull() ?: emptyList()
                val mappedProducts = products.map { response ->
                    Product(
                        id = response.id,
                        name = response.product_name,
                        price = response.price,
                        imageUrl = response.product_image ?: ""
                    )
                }
                val recyclerView = findViewById<RecyclerView>(R.id.rvRecommended)
                recyclerView.adapter = ProductAdapter(mappedProducts)
            } else {
                Toast.makeText(this@MainActivity, "Failed to load products: ${result.exceptionOrNull()?.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun requireStoreSelected(onSuccess: () -> Unit) {
        if (AppState.selectedStore == null) {
            Toast.makeText(this, "Please select your nearest store first!", Toast.LENGTH_SHORT).show()
            startActivity(Intent(this, StoreSelectionActivity::class.java))
        } else {
            onSuccess()
        }
    }

    private fun setupClickListeners() {
        // Hero "Start Scanning" button
        val btnStartScanning = findViewById<AppCompatButton>(R.id.btnStartScanning)
        btnStartScanning.setOnClickListener {
            requireStoreSelected {
                startActivity(Intent(this, ScanActivity::class.java))
            }
        }

        // Header QR scan icon
        val ivHeaderScan = findViewById<android.widget.ImageView>(R.id.ivHeaderScan)
        ivHeaderScan.setOnClickListener {
            requireStoreSelected {
                startActivity(Intent(this, ScanActivity::class.java))
            }
        }

        // Quick Action Grid
        val llScanProduct = findViewById<LinearLayout>(R.id.llScanProduct)
        llScanProduct.setOnClickListener {
            requireStoreSelected {
                startActivity(Intent(this, ScanActivity::class.java))
            }
        }
        val llMyCart = findViewById<LinearLayout>(R.id.llMyCart)
        llMyCart.setOnClickListener {
            startActivity(Intent(this, CartActivity::class.java))
        }
        val llOrders = findViewById<LinearLayout>(R.id.llOrders)
        llOrders.setOnClickListener {
            startActivity(Intent(this, OrdersActivity::class.java))
        }
        val llOffers = findViewById<LinearLayout>(R.id.llOffers)
        llOffers.setOnClickListener {
            startActivity(Intent(this, OffersActivity::class.java))
        }
        val llAiAssistant = findViewById<LinearLayout>(R.id.llAiAssistant)
        llAiAssistant.setOnClickListener {
            startActivity(Intent(this, AiAssistantActivity::class.java))
        }

        // Store Selection Selector Card
        val cardStoreSelector = findViewById<androidx.cardview.widget.CardView>(R.id.cardStoreSelector)
        cardStoreSelector.setOnClickListener {
            startActivity(Intent(this, StoreSelectionActivity::class.java))
        }

        // Wallet & Loyalty cards
        val llWallet = findViewById<androidx.cardview.widget.CardView>(R.id.llWallet)
        llWallet.setOnClickListener {
            startActivity(Intent(this, CartActivity::class.java))
        }
        val llLoyaltyPoints = findViewById<androidx.cardview.widget.CardView>(R.id.llLoyaltyPoints)
        llLoyaltyPoints.setOnClickListener {
            startActivity(Intent(this, LoyaltyActivity::class.java))
        }

        // View Offers promo banner button
        val btnViewOffers = findViewById<AppCompatButton>(R.id.btnViewOffers)
        btnViewOffers.setOnClickListener {
            startActivity(Intent(this, OffersActivity::class.java))
        }

        // Bottom nav items
        val fabScan = findViewById<android.view.View>(R.id.fabScan)
        fabScan.setOnClickListener {
            requireStoreSelected {
                startActivity(Intent(this, ScanActivity::class.java))
            }
        }

        // Bottom bar nav
        val llNavHome = findViewById<LinearLayout>(R.id.llNavHome)
        llNavHome.setOnClickListener {
            Toast.makeText(this, "Home", Toast.LENGTH_SHORT).show()
        }
        val llNavScan = findViewById<LinearLayout>(R.id.llNavScan)
        llNavScan.setOnClickListener {
            requireStoreSelected {
                startActivity(Intent(this, ScanActivity::class.java))
            }
        }
        val llNavOrders = findViewById<LinearLayout>(R.id.llNavOrders)
        llNavOrders.setOnClickListener {
            startActivity(Intent(this, OrdersActivity::class.java))
        }
        val llNavProfile = findViewById<LinearLayout>(R.id.llNavProfile)
        llNavProfile.setOnClickListener {
            startActivity(Intent(this, ProfileActivity::class.java))
        }

        // Add Premium Touch scaling animations
        addPressReleaseAnimation(
            btnStartScanning,
            ivHeaderScan,
            llScanProduct,
            llMyCart,
            llOrders,
            llOffers,
            llAiAssistant,
            cardStoreSelector,
            llWallet,
            llLoyaltyPoints,
            btnViewOffers,
            fabScan,
            llNavHome,
            llNavScan,
            llNavOrders,
            llNavProfile
        )
    }

    private fun addPressReleaseAnimation(vararg views: View?) {
        for (v in views) {
            v?.setOnTouchListener { _, event ->
                when (event.action) {
                    MotionEvent.ACTION_DOWN -> {
                        v.animate().scaleX(0.96f).scaleY(0.96f).setDuration(80).start()
                    }
                    MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                        v.animate().scaleX(1.0f).scaleY(1.0f).setDuration(80).start()
                    }
                }
                false
            }
        }
    }

    override fun onResume() {
        super.onResume()
        loadUserProfile()
        
        if (AppState.selectedStore == null) {
            val savedStoreJson = SessionManager.getSelectedStoreJson()
            if (!savedStoreJson.isNullOrBlank()) {
                try {
                    AppState.selectedStore = com.google.gson.Gson().fromJson(
                        savedStoreJson,
                        com.scanngo.models.StoreItem::class.java
                    )
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }
        }

        AppState.selectedStore?.let { store ->
            findViewById<android.widget.TextView>(R.id.tvHomeSelectedStore).text = store.name
            findViewById<android.widget.TextView>(R.id.tvHomeStoreDistance).text =
                "${store.distance} · Open · Closes at ${store.closingTime}"
            
            // Turn status indicator dot green when active store is chosen
            findViewById<android.view.View>(R.id.viewStoreStatusDot)?.let { dot ->
                dot.backgroundTintList = android.content.res.ColorStateList.valueOf(
                    android.graphics.Color.parseColor("#4CAF50")
                )
            }
            loadRecommendedProducts(store.id)
        } ?: run {
            findViewById<android.widget.TextView>(R.id.tvHomeSelectedStore).text = "Select Store"
            findViewById<android.widget.TextView>(R.id.tvHomeStoreDistance).text = "No store selected"
            findViewById<android.view.View>(R.id.viewStoreStatusDot)?.let { dot ->
                dot.backgroundTintList = android.content.res.ColorStateList.valueOf(
                    android.graphics.Color.parseColor("#9E9E9E")
                )
            }
            setupDummyProducts()
        }
    }
}