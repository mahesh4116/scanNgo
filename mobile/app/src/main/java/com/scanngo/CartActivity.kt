package com.scanngo

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.widget.NestedScrollView
import androidx.lifecycle.ViewModelProvider
import androidx.recyclerview.widget.ItemTouchHelper
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.android.material.snackbar.Snackbar
import com.scanngo.adapters.CartAdapter

class CartActivity : AppCompatActivity() {

    private lateinit var viewModel: CartViewModel
    private lateinit var adapter: CartAdapter

    // Views
    private lateinit var rvCartItems: RecyclerView
    private lateinit var scrollCartContent: NestedScrollView
    private lateinit var llEmptyCart: LinearLayout
    private lateinit var llBottomPay: LinearLayout
    private lateinit var tvCartCount: TextView
    private lateinit var tvSubtotalTitle: TextView
    private lateinit var tvSubtotal: TextView
    private lateinit var tvStoreDiscount: TextView
    private lateinit var tvTaxGst: TextView
    private lateinit var tvTotal: TextView
    private lateinit var btnProceedToPay: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_cart)

        // Bind views
        rvCartItems      = findViewById(R.id.rvCartItems)
        scrollCartContent = findViewById(R.id.scrollCartContent)
        llEmptyCart      = findViewById(R.id.llEmptyCart)
        llBottomPay      = findViewById(R.id.llBottomPay)
        tvCartCount      = findViewById(R.id.tvCartCount)
        tvSubtotalTitle  = findViewById(R.id.tvSubtotalTitle)
        tvSubtotal       = findViewById(R.id.tvSubtotal)
        tvStoreDiscount  = findViewById(R.id.tvStoreDiscount)
        tvTaxGst         = findViewById(R.id.tvTaxGst)
        tvTotal          = findViewById(R.id.tvTotal)
        btnProceedToPay  = findViewById(R.id.btnProceedToPay)

        // ViewModel
        viewModel = ViewModelProvider(this)[CartViewModel::class.java]

        // Adapter
        adapter = CartAdapter(
            onQtyChanged = { item, newQty ->
                viewModel.updateQuantity(item, newQty)
            },
            onDeleteRequested = { item ->
                AlertDialog.Builder(this)
                    .setTitle("Remove Item?")
                    .setMessage("Remove ${item.productName} from cart?")
                    .setPositiveButton("Remove") { _, _ ->
                        viewModel.deleteItem(item)
                        showUndoSnackbar(item.productName)
                    }
                    .setNegativeButton("Cancel", null)
                    .show()
            }
        )

        rvCartItems.layoutManager = LinearLayoutManager(this)
        rvCartItems.adapter = adapter

        // Swipe-to-delete gesture
        val swipeCallback = object : ItemTouchHelper.SimpleCallback(0, ItemTouchHelper.LEFT or ItemTouchHelper.RIGHT) {
            override fun onMove(rv: RecyclerView, vh: RecyclerView.ViewHolder, target: RecyclerView.ViewHolder) = false
            override fun onSwiped(viewHolder: RecyclerView.ViewHolder, direction: Int) {
                val item = adapter.getItemAt(viewHolder.adapterPosition)
                viewModel.deleteItem(item)
                showUndoSnackbar(item.productName)
            }
        }
        ItemTouchHelper(swipeCallback).attachToRecyclerView(rvCartItems)

        // Observe cart items
        viewModel.cartItems.observe(this) { items ->
            adapter.submitList(items)
            val isEmpty = items.isEmpty()
            scrollCartContent.visibility = if (isEmpty) View.GONE else View.VISIBLE
            llEmptyCart.visibility       = if (isEmpty) View.VISIBLE else View.GONE
            llBottomPay.visibility       = if (isEmpty) View.GONE else View.VISIBLE

            val totalItems = items.sumOf { it.quantity }
            tvCartCount.text = "$totalItems ${if (totalItems == 1) "item" else "items"}"
            tvSubtotalTitle.text = "Subtotal ($totalItems ${if (totalItems == 1) "item" else "items"})"
        }

        // Observe totals
        viewModel.subtotal.observe(this) { tvSubtotal.text = "₹${it.toInt()}" }
        viewModel.discount.observe(this) { tvStoreDiscount.text = "−₹${it.toInt()}" }
        viewModel.gst.observe(this)      { tvTaxGst.text = "+₹${it.toInt()}" }
        viewModel.finalTotal.observe(this) {
            tvTotal.text = "₹${it.toInt()}"
            btnProceedToPay.text = "Proceed to Pay ₹${it.toInt()} →"
        }

        // Observe cloud sync toast
        viewModel.cloudSyncStatus.observe(this) { msg ->
            if (!msg.isNullOrEmpty()) {
                Toast.makeText(this, msg, Toast.LENGTH_SHORT).show()
                viewModel.clearCloudStatus()
            }
        }

        // Buttons
        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }

        btnProceedToPay.setOnClickListener {
            startActivity(Intent(this, CheckoutActivity::class.java))
        }

        // Empty cart → scan button
        findViewById<androidx.appcompat.widget.AppCompatButton>(R.id.btnScanProducts).setOnClickListener {
            startActivity(Intent(this, ScanActivity::class.java))
        }
    }

    private fun showUndoSnackbar(productName: String) {
        Snackbar.make(rvCartItems, "$productName removed", Snackbar.LENGTH_LONG)
            .setAction("UNDO") { viewModel.undoDelete() }
            .setActionTextColor(getColor(android.R.color.holo_orange_light))
            .show()
    }
}
