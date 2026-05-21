package com.scanngo

import android.os.Bundle
import android.view.Gravity
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.scanngo.data.SessionManager
import com.scanngo.repository.LoyaltyRepository
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Locale

class LoyaltyActivity : AppCompatActivity() {

    private val loyaltyRepository = LoyaltyRepository()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_loyalty)

        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        // Setup dynamic user name
        lifecycleScope.launch {
            val name = SessionManager.fullNameFlow.firstOrNull() ?: "User"
            findViewById<TextView>(R.id.tvLoyaltyUserName)?.text = name
        }

        loadLoyaltyData()
    }

    private fun loadLoyaltyData() {
        lifecycleScope.launch {
            // Load Points
            val pointsResult = loyaltyRepository.getPoints()
            pointsResult.onSuccess { response ->
                val points = response.loyalty_points
                findViewById<TextView>(R.id.tvLoyaltyPoints)?.text = points.toString()
                findViewById<TextView>(R.id.tvRedeemSubtitle)?.text = 
                    "$points pts = ₹${response.rupee_value.toInt()} off your next order"

                // Progress to Platinum (assume next tier at 1000 points)
                val target = 1000
                val diff = target - (points % target)
                val progress = ((points.toDouble() / target) * 100).toInt() % 100
                
                findViewById<TextView>(R.id.tvLoyaltyTierProgress)?.text = "$diff pts to Platinum 💎"
                findViewById<ProgressBar>(R.id.progressBarLoyalty)?.progress = progress

                findViewById<TextView>(R.id.btnRedeemNow).setOnClickListener {
                    Toast.makeText(
                        this@LoyaltyActivity,
                        "$points points redeemed — ₹${response.rupee_value.toInt()} discount applied!",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }.onFailure { e ->
                Toast.makeText(this@LoyaltyActivity, "Failed to load loyalty points: ${e.message}", Toast.LENGTH_SHORT).show()
            }

            // Load History
            val historyResult = loyaltyRepository.getHistory()
            historyResult.onSuccess { historyItems ->
                val container = findViewById<LinearLayout>(R.id.llLoyaltyHistoryItems)
                if (container != null) {
                    container.removeAllViews()
                    for (item in historyItems) {
                        val row = LinearLayout(this@LoyaltyActivity).apply {
                            layoutParams = LinearLayout.LayoutParams(
                                LinearLayout.LayoutParams.MATCH_PARENT,
                                LinearLayout.LayoutParams.WRAP_CONTENT
                            ).apply {
                                setMargins(0, 0, 0, dpToPx(10))
                            }
                            orientation = LinearLayout.HORIZONTAL
                            gravity = Gravity.CENTER_VERTICAL
                        }

                        val tvTitle = TextView(this@LoyaltyActivity).apply {
                            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                            text = item.description
                            textSize = 12f
                            setTextColor(android.graphics.Color.parseColor("#1A1A1A"))
                        }

                        val tvDate = TextView(this@LoyaltyActivity).apply {
                            layoutParams = LinearLayout.LayoutParams(
                                LinearLayout.LayoutParams.WRAP_CONTENT,
                                LinearLayout.LayoutParams.WRAP_CONTENT
                            ).apply {
                                marginEnd = dpToPx(12)
                            }
                            text = try {
                                val parser = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.getDefault())
                                val formatter = SimpleDateFormat("dd MMM yyyy", Locale.getDefault())
                                parser.parse(item.created_at.substringBefore("."))?.let { formatter.format(it) } ?: item.created_at
                            } catch (e: Exception) {
                                item.created_at
                            }
                            textSize = 11f
                            setTextColor(android.graphics.Color.parseColor("#9E9E9E"))
                        }

                        val tvPoints = TextView(this@LoyaltyActivity).apply {
                            layoutParams = LinearLayout.LayoutParams(
                                LinearLayout.LayoutParams.WRAP_CONTENT,
                                LinearLayout.LayoutParams.WRAP_CONTENT
                            )
                            val isEarned = item.type.lowercase() == "earned" || item.points > 0
                            text = if (isEarned) "+${item.points} pts" else "${item.points} pts"
                            textSize = 13f
                            setTextColor(android.graphics.Color.parseColor(if (isEarned) "#00C851" else "#FF6500"))
                        }

                        row.addView(tvTitle)
                        row.addView(tvDate)
                        row.addView(tvPoints)
                        container.addView(row)
                    }
                }
            }.onFailure { e ->
                Toast.makeText(this@LoyaltyActivity, "Failed to load points history", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun dpToPx(dp: Int): Int {
        return (dp * resources.displayMetrics.density).toInt()
    }
}

