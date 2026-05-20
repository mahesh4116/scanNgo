package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class QRExitPassActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_qr_exit_pass)

        val orderId   = intent.getStringExtra("ORDER_ID")   ?: "SNG-4892"
        val amount    = intent.getDoubleExtra("AMOUNT", 160.0)
        val store     = intent.getStringExtra("STORE")      ?: "DMart, Indiranagar"
        val itemCount = intent.getIntExtra("ITEMS", 5)

        findViewById<TextView>(R.id.tvOrderNumber).text   = "Order #$orderId"
        findViewById<TextView>(R.id.tvPaidAmount).text    = "₹${amount.toInt()} paid securely"
        findViewById<TextView>(R.id.tvOrderStore).text    = "📍 $store"
        findViewById<TextView>(R.id.tvOrderItemsCount).text = "🛒 $itemCount items purchased"
        findViewById<TextView>(R.id.tvOrderTotal).text    = "💰 Total paid: ₹${amount.toInt()}"

        findViewById<TextView>(R.id.btnSaveReceipt).setOnClickListener {
            Toast.makeText(this, "Receipt saved!", Toast.LENGTH_SHORT).show()
        }

        findViewById<TextView>(R.id.btnContinueShopping).setOnClickListener {
            startActivity(Intent(this, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_CLEAR_TOP
            })
        }
    }
}
