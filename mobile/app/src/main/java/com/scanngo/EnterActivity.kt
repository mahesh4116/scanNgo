package com.scanngo

import android.content.Intent
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.scanngo.data.SessionManager
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch

class EnterActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_enter)

        lifecycleScope.launch {
            delay(1500)
            val isLoggedIn = SessionManager.isLoggedInFlow.first()
            if (isLoggedIn) {
                val role = SessionManager.getRole()
                val targetActivity = if (role == "store_owner") {
                    StorePortalActivity::class.java
                } else {
                    MainActivity::class.java
                }
                startActivity(Intent(this@EnterActivity, targetActivity))
            } else {
                startActivity(Intent(this@EnterActivity, AuthActivity::class.java))
            }
            finish()
        }
    }
}

