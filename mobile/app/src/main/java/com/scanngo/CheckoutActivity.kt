package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.scanngo.models.CartRepository
import com.scanngo.models.Order
import com.scanngo.models.OrderStatus
import com.scanngo.repository.OrderRepository
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class CheckoutActivity : AppCompatActivity() {

    private val orderRepository = OrderRepository()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_checkout)

        val repository = CartRepository(this)
        val store = AppState.selectedStore

        val tvStoreName = findViewById<TextView>(R.id.tvCheckoutStoreName)
        val tvItemsSummary = findViewById<TextView>(R.id.tvCheckoutItemsSummary)
        val tvSubtotal = findViewById<TextView>(R.id.tvCheckoutSubtotal)
        val tvDiscount = findViewById<TextView>(R.id.tvCheckoutDiscount)
        val tvTaxGst = findViewById<TextView>(R.id.tvCheckoutTaxGst)
        val tvTotal = findViewById<TextView>(R.id.tvCheckoutTotal)
        val btnPayNow = findViewById<TextView>(R.id.btnPayNow)

        tvStoreName.text = "📍 ${store?.name ?: "Unknown Store"}"

        // Fetch cart data from Room
        lifecycleScope.launch {
            val storeId = store?.id ?: ""
            val items = repository.getCartForStoreSync(storeId)
            val itemCount = items.sumOf { it.quantity }
            
            val subtotal = items.sumOf { it.productPrice * it.quantity }
            val gst = subtotal * 0.18
            val discount = subtotal * 0.10
            val total = subtotal + gst - discount

            tvItemsSummary.text = "$itemCount items · ₹${total.toInt()}"
            tvSubtotal.text = "₹${subtotal.toInt()}"
            tvDiscount.text = "−₹${discount.toInt()}"
            tvTaxGst.text = "+₹${gst.toInt()}"
            tvTotal.text = "₹${total.toInt()}"
            btnPayNow.text = "Pay ₹${total.toInt()} Securely →"

            btnPayNow.setOnClickListener {
                if (storeId.isEmpty()) {
                    Toast.makeText(this@CheckoutActivity, "No store selected", Toast.LENGTH_SHORT).show()
                    return@setOnClickListener
                }
                
                btnPayNow.isEnabled = false
                btnPayNow.text = "Processing Order..."
                
                lifecycleScope.launch {
                    val result = orderRepository.placeOrder(
                        storeId = storeId,
                        paymentMethod = "upi",
                        loyaltyPointsToRedeem = 0 // default for now
                    )
                    
                    result.onSuccess { orderResponse ->
                        // 1. Clear cart in Room
                        repository.clearCartForStore(storeId)

                        // 2. Add to order history for compatibility
                        val status = when (orderResponse.order_status.lowercase()) {
                            "completed", "paid", "delivered" -> OrderStatus.COMPLETED
                            "cancelled" -> OrderStatus.CANCELLED
                            else -> OrderStatus.ACTIVE
                        }
                        val dateStr = SimpleDateFormat("dd MMM yyyy", Locale.getDefault()).format(Date())
                        val newOrder = Order(
                            id = orderResponse.order_number,
                            storeName = store?.name ?: "Scan N Go Store",
                            date = dateStr,
                            itemCount = itemCount,
                            totalAmount = orderResponse.order_total,
                            status = status
                        )
                        AppState.ordersList.add(0, newOrder)

                        // 3. Open QR Exit Pass Activity with dynamic QR token
                        startActivity(Intent(this@CheckoutActivity, QRExitPassActivity::class.java).apply {
                            putExtra("ORDER_ID", orderResponse.order_number)
                            putExtra("AMOUNT", orderResponse.order_total)
                            putExtra("STORE", store?.name ?: "Scan N Go Store")
                            putExtra("ITEMS", itemCount)
                            putExtra("QR_CODE", orderResponse.qr_code ?: orderResponse.id)
                        })
                        finish()
                    }.onFailure { exception ->
                        btnPayNow.isEnabled = true
                        btnPayNow.text = "Pay ₹${total.toInt()} Securely →"
                        Toast.makeText(
                            this@CheckoutActivity,
                            "Failed to place order: ${exception.message}",
                            Toast.LENGTH_LONG
                        ).show()
                    }
                }
            }
        }

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }
    }
}

