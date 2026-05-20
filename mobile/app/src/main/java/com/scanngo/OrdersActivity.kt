package com.scanngo

import android.os.Bundle
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.adapters.OrderAdapter
import com.scanngo.models.Order
import com.scanngo.models.OrderStatus

class OrdersActivity : AppCompatActivity() {

    private val allOrders = listOf(
        Order("SNG-4892", "DMart, Indiranagar",   "20 May 2026", 5, 160.0, OrderStatus.COMPLETED),
        Order("SNG-4756", "Big Bazaar, CMH Road", "18 May 2026", 3, 220.0, OrderStatus.COMPLETED),
        Order("SNG-4621", "DMart, Indiranagar",   "15 May 2026", 2,  85.0, OrderStatus.COMPLETED),
        Order("SNG-4510", "Reliance Fresh",       "10 May 2026", 4,   0.0, OrderStatus.CANCELLED)
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_orders)

        val rv = findViewById<RecyclerView>(R.id.rvOrders)
        rv.layoutManager = LinearLayoutManager(this)
        rv.adapter = OrderAdapter(AppState.ordersList)

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }
    }
}
