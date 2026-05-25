package com.scanngo

import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.widget.EditText
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.android.material.bottomsheet.BottomSheetDialog
import com.google.android.material.floatingactionbutton.FloatingActionButton
import com.scanngo.adapters.InventoryAdapter
import com.scanngo.data.SessionManager
import com.scanngo.network.ApiClient
import com.scanngo.network.dto.ProductCreateRequest
import androidx.activity.result.contract.ActivityResultContracts
import com.scanngo.network.dto.ProductResponse
import kotlinx.coroutines.launch

class StorePortalActivity : AppCompatActivity() {

    private lateinit var tvStoreName: TextView
    private lateinit var tvStoreAddress: TextView
    private lateinit var tvTotalProductsCount: TextView
    private lateinit var tvLowStockCount: TextView
    private lateinit var tvStoreStatus: TextView
    private lateinit var rvInventory: RecyclerView
    private lateinit var layoutEmptyState: View
    private lateinit var fabAddProduct: FloatingActionButton
    private lateinit var ivLogout: ImageView

    private lateinit var inventoryAdapter: InventoryAdapter
    private val productsList = mutableListOf<ProductResponse>()

    private var etBarcodeRef: EditText? = null
    private var etProductNameRef: EditText? = null
    private var etCategoryRef: EditText? = null
    private var etPriceRef: EditText? = null
    private var etMrpRef: EditText? = null
    private var lastLookedUpBarcode: String? = null

    private val scanBarcodeLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        if (result.resultCode == RESULT_OK && result.data != null) {
            val barcode = result.data?.getStringExtra("SCANNED_BARCODE")
            if (!barcode.isNullOrEmpty()) {
                etBarcodeRef?.setText(barcode)
                triggerBarcodeLookup(barcode)
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_store_portal)

        // Initialize Views
        tvStoreName = findViewById(R.id.tvStoreName)
        tvStoreAddress = findViewById(R.id.tvStoreAddress)
        tvTotalProductsCount = findViewById(R.id.tvTotalProductsCount)
        tvLowStockCount = findViewById(R.id.tvLowStockCount)
        tvStoreStatus = findViewById(R.id.tvStoreStatus)
        rvInventory = findViewById(R.id.rvInventory)
        layoutEmptyState = findViewById(R.id.layoutEmptyState)
        fabAddProduct = findViewById(R.id.fabAddProduct)
        ivLogout = findViewById(R.id.ivLogout)

        // Setup RecyclerView
        rvInventory.layoutManager = LinearLayoutManager(this)
        inventoryAdapter = InventoryAdapter(productsList) { product ->
            showRestockDialog(product)
        }
        rvInventory.adapter = inventoryAdapter

        // Setup Listeners
        ivLogout.setOnClickListener {
            performLogout()
        }

        fabAddProduct.setOnClickListener {
            showAddProductBottomSheet()
        }

        // Load Store & Products data
        loadStoreData()
    }

    private fun loadStoreData() {
        lifecycleScope.launch {
            try {
                // Fetch Merchant Store details
                val storeResponse = ApiClient.apiService.getMerchantStore()
                if (storeResponse.isSuccessful && storeResponse.body() != null) {
                    val store = storeResponse.body()!!
                    tvStoreName.text = store.store_name
                    tvStoreAddress.text = "${store.address}, ${store.city}"
                    tvStoreStatus.text = store.status
                    if (store.status.equals("open", ignoreCase = true) || store.status.equals("active", ignoreCase = true)) {
                        tvStoreStatus.setTextColor(Color.parseColor("#2E7D32")) // Green
                    } else {
                        tvStoreStatus.setTextColor(Color.parseColor("#C62828")) // Red
                    }
                } else {
                    Toast.makeText(this@StorePortalActivity, "Failed to load store info", Toast.LENGTH_SHORT).show()
                }

                // Fetch Products list
                val productsResponse = ApiClient.apiService.getMerchantProducts()
                if (productsResponse.isSuccessful && productsResponse.body() != null) {
                    val products = productsResponse.body()!!
                    productsList.clear()
                    productsList.addAll(products)
                    inventoryAdapter.updateData(productsList)

                    // Update Metrics
                    tvTotalProductsCount.text = products.size.toString()
                    val lowStockCount = products.count { it.stock_quantity < 10 }
                    tvLowStockCount.text = lowStockCount.toString()

                    // Toggle empty state
                    if (products.isEmpty()) {
                        layoutEmptyState.visibility = View.VISIBLE
                        rvInventory.visibility = View.GONE
                    } else {
                        layoutEmptyState.visibility = View.GONE
                        rvInventory.visibility = View.VISIBLE
                    }
                } else {
                    val errorMsg = productsResponse.errorBody()?.string() ?: "Failed to load inventory"
                    Toast.makeText(this@StorePortalActivity, errorMsg, Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                e.printStackTrace()
                Toast.makeText(this@StorePortalActivity, "Network error: ${e.message}", Toast.LENGTH_LONG).show()
            }
        }
    }

    private fun showRestockDialog(product: ProductResponse) {
        val dialogView = LayoutInflater.from(this).inflate(R.layout.dialog_restock, null)
        val dialog = AlertDialog.Builder(this)
            .setView(dialogView)
            .create()

        val tvSub = dialogView.findViewById<TextView>(R.id.tvRestockProductSub)
        val etQty = dialogView.findViewById<EditText>(R.id.etRestockQty)
        val btnCancel = dialogView.findViewById<View>(R.id.btnRestockCancel)
        val btnUpdate = dialogView.findViewById<View>(R.id.btnRestockUpdate)

        tvSub.text = "Current: ${product.product_name} (${product.barcode})"
        etQty.setText(product.stock_quantity.toString())

        btnCancel.setOnClickListener {
            dialog.dismiss()
        }

        btnUpdate.setOnClickListener {
            val qtyStr = etQty.text.toString().trim()
            if (qtyStr.isEmpty()) {
                etQty.error = "Quantity is required"
                return@setOnClickListener
            }
            val qty = qtyStr.toIntOrNull()
            if (qty == null || qty < 0) {
                etQty.error = "Enter a valid positive number"
                return@setOnClickListener
            }

            lifecycleScope.launch {
                try {
                    val response = ApiClient.apiService.updateMerchantStock(product.id, qty)
                    if (response.isSuccessful) {
                        Toast.makeText(this@StorePortalActivity, "Stock updated successfully!", Toast.LENGTH_SHORT).show()
                        dialog.dismiss()
                        loadStoreData()
                    } else {
                        val error = response.errorBody()?.string() ?: "Failed to update stock"
                        Toast.makeText(this@StorePortalActivity, error, Toast.LENGTH_LONG).show()
                    }
                } catch (e: Exception) {
                    Toast.makeText(this@StorePortalActivity, "Error: ${e.message}", Toast.LENGTH_LONG).show()
                }
            }
        }

        dialog.show()
    }

    private fun showAddProductBottomSheet() {
        val bottomSheet = BottomSheetDialog(this)
        val view = LayoutInflater.from(this).inflate(R.layout.dialog_add_product, null)
        bottomSheet.setContentView(view)

        val etBarcode = view.findViewById<EditText>(R.id.etDialogBarcode)
        val etProductName = view.findViewById<EditText>(R.id.etDialogProductName)
        val etCategory = view.findViewById<EditText>(R.id.etDialogCategory)
        val etPrice = view.findViewById<EditText>(R.id.etDialogPrice)
        val etMrp = view.findViewById<EditText>(R.id.etDialogMrp)

        etBarcodeRef = etBarcode
        etProductNameRef = etProductName
        etCategoryRef = etCategory
        etPriceRef = etPrice
        etMrpRef = etMrp
        lastLookedUpBarcode = null

        val btnScanBarcode = view.findViewById<View>(R.id.btnDialogScanBarcode)
        btnScanBarcode.setOnClickListener {
            val intent = Intent(this, ScanActivity::class.java).apply {
                putExtra("IS_MERCHANT_SCAN", true)
            }
            scanBarcodeLauncher.launch(intent)
        }

        etBarcode.setOnFocusChangeListener { _, hasFocus ->
            if (!hasFocus) {
                val barcode = etBarcode.text.toString().trim()
                if (barcode.isNotEmpty()) {
                    triggerBarcodeLookup(barcode)
                }
            }
        }

        etBarcode.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: android.text.Editable?) {
                val barcode = s?.toString()?.trim() ?: ""
                if (barcode.length == 12 || barcode.length == 13) {
                    triggerBarcodeLookup(barcode)
                }
            }
        })

        bottomSheet.setOnDismissListener {
            etBarcodeRef = null
            etProductNameRef = null
            etCategoryRef = null
            etPriceRef = null
            etMrpRef = null
            lastLookedUpBarcode = null
        }
        val etStock = view.findViewById<EditText>(R.id.etDialogStock)
        val btnSave = view.findViewById<View>(R.id.btnDialogSave)

        btnSave.setOnClickListener {
            val barcode = etBarcode.text.toString().trim()
            val name = etProductName.text.toString().trim()
            val category = etCategory.text.toString().trim()
            val priceStr = etPrice.text.toString().trim()
            val mrpStr = etMrp.text.toString().trim()
            val stockStr = etStock.text.toString().trim()

            if (barcode.isEmpty()) { etBarcode.error = "Required"; return@setOnClickListener }
            if (name.isEmpty()) { etProductName.error = "Required"; return@setOnClickListener }
            if (category.isEmpty()) { etCategory.error = "Required"; return@setOnClickListener }
            if (priceStr.isEmpty()) { etPrice.error = "Required"; return@setOnClickListener }
            if (mrpStr.isEmpty()) { etMrp.error = "Required"; return@setOnClickListener }
            if (stockStr.isEmpty()) { etStock.error = "Required"; return@setOnClickListener }

            val price = priceStr.toDoubleOrNull()
            val mrp = mrpStr.toDoubleOrNull()
            val stock = stockStr.toIntOrNull()

            if (price == null || price < 0.0) { etPrice.error = "Invalid price"; return@setOnClickListener }
            if (mrp == null || mrp < 0.0) { etMrp.error = "Invalid MRP"; return@setOnClickListener }
            if (stock == null || stock < 0) { etStock.error = "Invalid stock count"; return@setOnClickListener }

            lifecycleScope.launch {
                try {
                    val request = ProductCreateRequest(
                        barcode = barcode,
                        product_name = name,
                        category = category,
                        price = price,
                        mrp = mrp,
                        stock_quantity = stock
                    )
                    val response = ApiClient.apiService.addMerchantProduct(request)
                    if (response.isSuccessful) {
                        Toast.makeText(this@StorePortalActivity, "Product added successfully!", Toast.LENGTH_SHORT).show()
                        bottomSheet.dismiss()
                        loadStoreData()
                    } else {
                        val error = response.errorBody()?.string() ?: "Failed to add product"
                        Toast.makeText(this@StorePortalActivity, error, Toast.LENGTH_LONG).show()
                    }
                } catch (e: Exception) {
                    Toast.makeText(this@StorePortalActivity, "Error: ${e.message}", Toast.LENGTH_LONG).show()
                }
            }
        }

        bottomSheet.show()
    }

    private fun triggerBarcodeLookup(barcode: String) {
        val cleanBarcode = barcode.trim()
        if (cleanBarcode.isEmpty() || cleanBarcode == lastLookedUpBarcode) return
        lastLookedUpBarcode = cleanBarcode

        lifecycleScope.launch {
            try {
                val response = ApiClient.apiService.lookupMerchantProduct(cleanBarcode)
                if (response.isSuccessful && response.body() != null) {
                    val info = response.body()!!
                    if (info.product_name.isNotEmpty()) {
                        etProductNameRef?.setText(info.product_name)
                    }
                    if (info.category.isNotEmpty()) {
                        etCategoryRef?.setText(info.category)
                    }
                    info.price?.let {
                        etPriceRef?.setText(it.toString())
                    }
                    info.mrp?.let {
                        etMrpRef?.setText(it.toString())
                    }
                    if (info.product_name.isNotEmpty() || info.category.isNotEmpty()) {
                        Toast.makeText(this@StorePortalActivity, "Product details auto-filled", Toast.LENGTH_SHORT).show()
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    private fun performLogout() {
        lifecycleScope.launch {
            SessionManager.clearSession()
            Toast.makeText(this@StorePortalActivity, "Logged out successfully", Toast.LENGTH_SHORT).show()
            startActivity(Intent(this@StorePortalActivity, AuthActivity::class.java))
            finish()
        }
    }
}
