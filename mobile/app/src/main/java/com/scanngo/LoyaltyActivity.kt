package com.scanngo

import android.os.Bundle
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class LoyaltyActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_loyalty)

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        findViewById<TextView>(R.id.btnRedeemNow).setOnClickListener {
            Toast.makeText(this, "780 points redeemed — ₹39 discount applied!", Toast.LENGTH_LONG).show()
        }
    }
}
