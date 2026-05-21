package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.scanngo.repository.AuthRepository
import com.scanngo.repository.OrderRepository
import com.scanngo.repository.UserRepository
import kotlinx.coroutines.launch

class ProfileActivity : AppCompatActivity() {

    private val authRepository = AuthRepository()
    private val userRepository = UserRepository()
    private val orderRepository = OrderRepository()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_profile)

        // Back button / action if any, wait, there's no back button in layout but let's check.
        // We can just add one if there is an ID, or since it's a NestedScrollView we can back out via back button.

        findViewById<LinearLayout>(R.id.llLogout).setOnClickListener {
            lifecycleScope.launch {
                authRepository.logout()
                val intent = Intent(this@ProfileActivity, AuthActivity::class.java)
                intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
                startActivity(intent)
                finish()
            }
        }

        loadProfileData()
    }

    private fun loadProfileData() {
        lifecycleScope.launch {
            // Load User profile
            val profileResult = userRepository.getProfile()
            profileResult.onSuccess { user ->
                findViewById<TextView>(R.id.tvProfileName)?.text = user.full_name
                findViewById<TextView>(R.id.tvProfileEmail)?.text = user.email
                findViewById<TextView>(R.id.tvProfileWallet)?.text = String.format("₹%.2f", user.wallet_balance)
                findViewById<TextView>(R.id.tvProfilePoints)?.text = user.loyalty_points.toString()
            }.onFailure { e ->
                Toast.makeText(this@ProfileActivity, "Failed to load profile details: ${e.message}", Toast.LENGTH_SHORT).show()
            }

            // Load Orders count
            val ordersResult = orderRepository.getOrderHistory()
            ordersResult.onSuccess { orders ->
                findViewById<TextView>(R.id.tvProfileOrdersCount)?.text = orders.size.toString()
            }.onFailure {
                // Silently ignore or set to 0
                findViewById<TextView>(R.id.tvProfileOrdersCount)?.text = "0"
            }
        }
    }
}

