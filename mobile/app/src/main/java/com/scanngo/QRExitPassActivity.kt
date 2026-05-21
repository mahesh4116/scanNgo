package com.scanngo

import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Color
import android.os.Bundle
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.google.zxing.BarcodeFormat
import com.google.zxing.MultiFormatWriter
import com.google.zxing.common.BitMatrix

class QRExitPassActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_qr_exit_pass)

        val orderId   = intent.getStringExtra("ORDER_ID")   ?: "SNG-4892"
        val amount    = intent.getDoubleExtra("AMOUNT", 160.0)
        val store     = intent.getStringExtra("STORE")      ?: "DMart, Indiranagar"
        val itemCount = intent.getIntExtra("ITEMS", 5)
        val qrCodeText = intent.getStringExtra("QR_CODE")   ?: orderId

        findViewById<TextView>(R.id.tvOrderNumber).text   = "Order #$orderId"
        findViewById<TextView>(R.id.tvPaidAmount).text    = "₹${amount.toInt()} paid securely"
        findViewById<TextView>(R.id.tvOrderStore).text    = "📍 $store"
        findViewById<TextView>(R.id.tvOrderItemsCount).text = "🛒 $itemCount items purchased"
        findViewById<TextView>(R.id.tvOrderTotal).text    = "💰 Total paid: ₹${amount.toInt()}"

        val ivQR = findViewById<ImageView>(R.id.ivExitPassQR)
        if (ivQR != null) {
            try {
                val bitmap = generateQRCode(qrCodeText, 500, 500)
                ivQR.setImageBitmap(bitmap)
            } catch (e: Exception) {
                e.printStackTrace()
                Toast.makeText(this, "Failed to generate QR Code", Toast.LENGTH_SHORT).show()
            }
        }

        findViewById<TextView>(R.id.btnSaveReceipt).setOnClickListener {
            Toast.makeText(this, "Receipt saved!", Toast.LENGTH_SHORT).show()
        }

        findViewById<TextView>(R.id.btnContinueShopping).setOnClickListener {
            startActivity(Intent(this, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_CLEAR_TOP
            })
        }
    }

    private fun generateQRCode(text: String, width: Int, height: Int): Bitmap {
        val bitMatrix: BitMatrix = MultiFormatWriter().encode(text, BarcodeFormat.QR_CODE, width, height)
        val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.RGB_565)
        for (x in 0 until width) {
            for (y in 0 until height) {
                bitmap.setPixel(x, y, if (bitMatrix.get(x, y)) Color.BLACK else Color.WHITE)
            }
        }
        return bitmap
    }
}
