package com.scanngo

import android.content.Intent
import android.graphics.Typeface
import android.os.Bundle
import android.text.method.HideReturnsTransformationMethod
import android.text.method.PasswordTransformationMethod
import android.view.View
import android.widget.EditText
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.widget.AppCompatButton
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.scanngo.repository.AuthRepository
import kotlinx.coroutines.launch

class AuthActivity : AppCompatActivity() {

    private var isSignUpMode = false
    private var selectedRole = "customer"
    private var isPasswordVisible = false
    private val authRepository = AuthRepository()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_auth)

        val tvTitle = findViewById<TextView>(R.id.tvAuthTitle)
        val etFullName = findViewById<EditText>(R.id.etFullName)
        val etPhone = findViewById<EditText>(R.id.etPhone)
        val etMobileEmail = findViewById<EditText>(R.id.etMobileEmail)
        val etPassword = findViewById<EditText>(R.id.etPassword)
        val ivTogglePassword = findViewById<ImageView>(R.id.ivTogglePassword)
        val btnLogin = findViewById<AppCompatButton>(R.id.btnLogin)
        val tvToggle = findViewById<TextView>(R.id.tvToggleAuthMode)
        
        val containerFullName = findViewById<View>(R.id.containerFullName)
        val containerPhone = findViewById<View>(R.id.containerPhone)
        val containerMobileEmail = findViewById<View>(R.id.containerMobileEmail)
        val containerStoreDetails = findViewById<View>(R.id.containerStoreDetails)
        
        val btnRoleCustomer = findViewById<TextView>(R.id.btnRoleCustomer)
        val btnRoleStore = findViewById<TextView>(R.id.btnRoleStore)

        val etStoreName = findViewById<EditText>(R.id.etStoreName)
        val etStoreAddress = findViewById<EditText>(R.id.etStoreAddress)
        val etStoreCity = findViewById<EditText>(R.id.etStoreCity)
        val etStorePincode = findViewById<EditText>(R.id.etStorePincode)

        // Helper to update role toggle UI
        fun updateRoleUI() {
            if (selectedRole == "customer") {
                btnRoleCustomer.setBackgroundResource(R.drawable.bg_button_orange)
                btnRoleCustomer.setTextColor(ContextCompat.getColor(this, android.R.color.white))
                btnRoleCustomer.setTypeface(null, Typeface.BOLD)

                btnRoleStore.setBackgroundResource(android.R.color.transparent)
                btnRoleStore.setTextColor(android.graphics.Color.parseColor("#5A5A5A"))
                btnRoleStore.setTypeface(null, Typeface.NORMAL)

                containerStoreDetails.visibility = View.GONE
            } else {
                btnRoleStore.setBackgroundResource(R.drawable.bg_button_orange)
                btnRoleStore.setTextColor(ContextCompat.getColor(this, android.R.color.white))
                btnRoleStore.setTypeface(null, Typeface.BOLD)

                btnRoleCustomer.setBackgroundResource(android.R.color.transparent)
                btnRoleCustomer.setTextColor(android.graphics.Color.parseColor("#5A5A5A"))
                btnRoleCustomer.setTypeface(null, Typeface.NORMAL)

                if (isSignUpMode) {
                    containerStoreDetails.visibility = View.VISIBLE
                } else {
                    containerStoreDetails.visibility = View.GONE
                }
            }
        }

        btnRoleCustomer.setOnClickListener {
            selectedRole = "customer"
            updateRoleUI()
        }

        btnRoleStore.setOnClickListener {
            selectedRole = "store_owner"
            updateRoleUI()
        }

        // Toggle Auth Mode (Login vs Sign Up)
        tvToggle?.setOnClickListener {
            isSignUpMode = !isSignUpMode
            if (isSignUpMode) {
                tvTitle?.text = "Create Account"
                containerFullName?.visibility = View.VISIBLE
                containerPhone?.visibility = View.VISIBLE
                containerMobileEmail?.visibility = View.GONE
                btnLogin.text = "Sign Up"
                tvToggle.text = "Already have an account? Login"
                if (selectedRole == "store_owner") {
                    containerStoreDetails.visibility = View.VISIBLE
                }
            } else {
                tvTitle?.text = "Login to continue"
                containerFullName?.visibility = View.GONE
                containerPhone?.visibility = View.GONE
                containerMobileEmail?.visibility = View.VISIBLE
                btnLogin.text = "Login"
                tvToggle.text = "Don't have an account? Sign Up"
                containerStoreDetails.visibility = View.GONE
            }
        }

        // Password Show/Hide Toggle
        ivTogglePassword.setOnClickListener {
            isPasswordVisible = !isPasswordVisible
            if (isPasswordVisible) {
                etPassword.transformationMethod = HideReturnsTransformationMethod.getInstance()
                ivTogglePassword.setImageResource(R.drawable.ic_eye_off)
            } else {
                etPassword.transformationMethod = PasswordTransformationMethod.getInstance()
                ivTogglePassword.setImageResource(R.drawable.ic_eye)
            }
            // Move cursor to the end
            etPassword.setSelection(etPassword.text.length)
        }

        btnLogin.setOnClickListener {
            if (isSignUpMode) {
                val fullName = etFullName?.text?.toString()?.trim().orEmpty()
                val phone = etPhone?.text?.toString()?.trim().orEmpty()
                val password = etPassword.text.toString().trim()

                if (fullName.isEmpty()) {
                    etFullName?.error = "Please enter your name"
                    return@setOnClickListener
                }
                if (phone.isEmpty()) {
                    etPhone?.error = "Please enter phone number"
                    return@setOnClickListener
                }
                if (password.length < 8) {
                    etPassword.error = "Password must be at least 8 characters"
                    return@setOnClickListener
                }

                var storeName: String? = null
                var address: String? = null
                var city: String? = null
                var pincode: String? = null

                if (selectedRole == "store_owner") {
                    storeName = etStoreName.text.toString().trim()
                    address = etStoreAddress.text.toString().trim()
                    city = etStoreCity.text.toString().trim()
                    pincode = etStorePincode.text.toString().trim()

                    if (storeName.isEmpty()) {
                        etStoreName.error = "Store Name is required"
                        return@setOnClickListener
                    }
                    if (address.isEmpty()) {
                        etStoreAddress.error = "Address is required"
                        return@setOnClickListener
                    }
                    if (city.isEmpty()) {
                        etStoreCity.error = "City is required"
                        return@setOnClickListener
                    }
                    if (pincode.isEmpty()) {
                        etStorePincode.error = "Pincode is required"
                        return@setOnClickListener
                    }
                }

                btnLogin.isEnabled = false
                btnLogin.text = "Registering..."
                lifecycleScope.launch {
                    val result = authRepository.signup(
                        name = fullName,
                        email = null,
                        phone = phone,
                        password = password,
                        role = selectedRole,
                        storeName = storeName,
                        address = address,
                        city = city,
                        pincode = pincode
                    )
                    btnLogin.isEnabled = true
                    btnLogin.text = "Sign Up"
                    if (result.isSuccess) {
                        Toast.makeText(this@AuthActivity, "Signup Successful!", Toast.LENGTH_SHORT).show()
                        navigateToDashboard(result.getOrNull()?.role)
                    } else {
                        Toast.makeText(this@AuthActivity, "Signup Failed: ${result.exceptionOrNull()?.message}", Toast.LENGTH_LONG).show()
                    }
                }
            } else {
                val phone = etMobileEmail.text.toString().trim()
                val password = etPassword.text.toString().trim()

                if (phone.isEmpty()) {
                    etMobileEmail.error = "Please enter mobile number"
                    return@setOnClickListener
                }
                if (password.isEmpty()) {
                    etPassword.error = "Please enter password"
                    return@setOnClickListener
                }

                btnLogin.isEnabled = false
                btnLogin.text = "Logging in..."
                lifecycleScope.launch {
                    val result = authRepository.login(phone, password)
                    btnLogin.isEnabled = true
                    btnLogin.text = "Login"
                    if (result.isSuccess) {
                        Toast.makeText(this@AuthActivity, "Login Successful!", Toast.LENGTH_SHORT).show()
                        navigateToDashboard(result.getOrNull()?.role)
                    } else {
                        Toast.makeText(this@AuthActivity, "Login Failed: ${result.exceptionOrNull()?.message}", Toast.LENGTH_LONG).show()
                    }
                }
            }
        }
    }

    private fun navigateToDashboard(role: String?) {
        val targetActivity = if (role == "store_owner") {
            StorePortalActivity::class.java
        } else {
            MainActivity::class.java
        }
        startActivity(Intent(this, targetActivity))
        finish()
    }
}
