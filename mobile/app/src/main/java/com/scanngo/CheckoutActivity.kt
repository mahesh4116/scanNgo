package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.scanngo.models.CartRepository
import com.scanngo.models.Order
import com.scanngo.models.OrderStatus
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class CheckoutActivity : AppCompatActivity() {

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
            val storeId = store?.id?.toString() ?: ""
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
                lifecycleScope.launch {
                    // 1. Clear cart in Room
                    repository.clearCartForStore(storeId)

                    // 2. Add to order history
                    val orderId = "SNG-${System.currentTimeMillis().toString().takeLast(6)}"
                    val dateStr = SimpleDateFormat("dd MMM yyyy", Locale.getDefault()).format(Date())
                    val newOrder = Order(
                        id = orderId,
                        storeName = store?.name ?: "Unknown Store",
                        date = dateStr,
                        itemCount = itemCount,
                        totalAmount = total,
                        status = OrderStatus.COMPLETED
                    )
                    AppState.ordersList.add(0, newOrder)

                    // 3. Open QR Exit Pass Activity
                    startActivity(Intent(this@CheckoutActivity, QRExitPassActivity::class.java).apply {
                        putExtra("ORDER_ID", orderId)
                        putExtra("AMOUNT", total)
                        putExtra("STORE", store?.name ?: "Unknown Store")
                        putExtra("ITEMS", itemCount)
                    })
                    finish()
                }
            }
        }

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }
    }
}
