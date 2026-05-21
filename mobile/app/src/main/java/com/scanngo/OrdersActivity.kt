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
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Locale

class OrdersActivity : AppCompatActivity() {

    private val orderRepository = OrderRepository()
    private lateinit var rvOrders: RecyclerView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_orders)

        rvOrders = findViewById(R.id.rvOrders)
        rvOrders.layoutManager = LinearLayoutManager(this)
        rvOrders.adapter = OrderAdapter(AppState.ordersList)

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        loadOrderHistory()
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
                        status = status
                    )
                }

                AppState.ordersList.clear()
                AppState.ordersList.addAll(mappedOrders)
                rvOrders.adapter?.notifyDataSetChanged()
            }.onFailure { exception ->
                Toast.makeText(
                    this@OrdersActivity,
                    "Failed to load order history: ${exception.message}",
                    Toast.LENGTH_LONG
                ).show()
            }
        }
    }
}

