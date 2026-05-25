package com.scanngo

import android.os.Bundle
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.adapters.OrderAdapter
import com.scanngo.models.Order
import com.scanngo.models.OrderStatus
import com.scanngo.repository.OrderRepository
import com.scanngo.repository.UserRepository
import android.graphics.Color
import androidx.core.content.ContextCompat
import androidx.core.content.res.ResourcesCompat
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Locale

class OrdersActivity : AppCompatActivity() {

    private val orderRepository = OrderRepository()
    private lateinit var rvOrders: RecyclerView
    private var selectedTabId = R.id.tabAll

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_orders)

        rvOrders = findViewById(R.id.rvOrders)
        rvOrders.layoutManager = LinearLayoutManager(this)
        rvOrders.adapter = OrderAdapter(getFilteredOrders())

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        setupFilterTabs()
        loadOrderHistory()
    }

    private fun setupFilterTabs() {
        val tabs = listOf(R.id.tabAll, R.id.tabCompleted, R.id.tabActive, R.id.tabCancelled)
        for (tabId in tabs) {
            findViewById<TextView>(tabId).setOnClickListener {
                if (selectedTabId != tabId) {
                    selectedTabId = tabId
                    updateTabStyles()
                    filterAndDisplayOrders()
                }
            }
        }
        updateTabStyles()
    }

    private fun updateTabStyles() {
        val tabs = listOf(R.id.tabAll, R.id.tabCompleted, R.id.tabActive, R.id.tabCancelled)
        val boldFont = ResourcesCompat.getFont(this, R.font.poppins_bold)
        val regularFont = ResourcesCompat.getFont(this, R.font.poppins_regular)

        for (tabId in tabs) {
            val tabView = findViewById<TextView>(tabId)
            if (tabId == selectedTabId) {
                tabView.setBackgroundResource(R.drawable.bg_pill_orange)
                tabView.setTextColor(ContextCompat.getColor(this, android.R.color.white))
                tabView.typeface = boldFont
            } else {
                tabView.setBackgroundResource(R.drawable.bg_store_card_normal)
                tabView.setTextColor(Color.parseColor("#757575"))
                tabView.typeface = regularFont
            }
        }
    }

    private fun getFilteredOrders(): List<Order> {
        return when (selectedTabId) {
            R.id.tabCompleted -> AppState.ordersList.filter { it.status == OrderStatus.COMPLETED }
            R.id.tabActive -> AppState.ordersList.filter { it.status == OrderStatus.ACTIVE }
            R.id.tabCancelled -> AppState.ordersList.filter { it.status == OrderStatus.CANCELLED }
            else -> AppState.ordersList
        }
    }

    private fun filterAndDisplayOrders() {
        val adapter = rvOrders.adapter as? OrderAdapter
        adapter?.updateOrders(getFilteredOrders())
    }

    private fun loadOrderHistory() {
        lifecycleScope.launch {
            val result = orderRepository.getOrderHistory()
            result.onSuccess { orderResponses ->
                val mappedOrders = orderResponses.map { response ->
                    val status = when (response.order_status.lowercase()) {
                        "completed", "paid", "delivered" -> OrderStatus.COMPLETED
                        "cancelled" -> OrderStatus.CANCELLED
                        else -> OrderStatus.ACTIVE
                    }
                    
                    val dateStr = try {
                        val parser = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.getDefault())
                        val formatter = SimpleDateFormat("dd MMM yyyy", Locale.getDefault())
                        parser.parse(response.created_at.substringBefore("."))?.let { formatter.format(it) } ?: response.created_at
                    } catch (e: Exception) {
                        response.created_at
                    }

                    Order(
                        id = response.order_number,
                        storeName = "Scan N Go Store",
                        date = dateStr,
                        itemCount = response.items.sumOf { it.quantity },
                        totalAmount = response.order_total,
                        status = status,
                        discountAmount = response.discount_amount,
                        qrCode = response.qr_code
                    )
                }

                AppState.ordersList.clear()
                AppState.ordersList.addAll(mappedOrders)
                filterAndDisplayOrders()
                updateShoppingStats()
            }.onFailure { exception ->
                Toast.makeText(
                    this@OrdersActivity,
                    "Failed to load order history: ${exception.message}",
                    Toast.LENGTH_LONG
                ).show()
            }
        }
    }

    private fun updateShoppingStats() {
        val totalOrders = AppState.ordersList.size
        val totalSaved = AppState.ordersList.sumOf { it.discountAmount }
        
        findViewById<TextView>(R.id.tvStatsOrdersCount).text = totalOrders.toString()
        findViewById<TextView>(R.id.tvStatsTotalSaved).text = "₹${totalSaved.toInt()}"

        lifecycleScope.launch {
            val userRepository = UserRepository()
            val profileResult = userRepository.getProfile()
            if (profileResult.isSuccess) {
                val profile = profileResult.getOrNull()
                if (profile != null) {
                    findViewById<TextView>(R.id.tvStatsLoyaltyPoints).text = profile.loyalty_points.toString()
                }
            }
        }
    }
}

