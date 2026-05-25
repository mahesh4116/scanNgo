package com.scanngo.adapters

import android.content.Intent
import android.graphics.Color
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.QRExitPassActivity
import com.scanngo.R
import com.scanngo.models.Order
import com.scanngo.models.OrderStatus

class OrderAdapter(private var orders: List<Order>) :
    RecyclerView.Adapter<OrderAdapter.ViewHolder>() {

    fun updateOrders(newOrders: List<Order>) {
        this.orders = newOrders
        notifyDataSetChanged()
    }

    inner class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val tvOrderId: TextView    = view.findViewById(R.id.tvOrderId)
        val tvStore: TextView      = view.findViewById(R.id.tvOrderStore)
        val tvItems: TextView      = view.findViewById(R.id.tvOrderItems)
        val tvAmount: TextView     = view.findViewById(R.id.tvOrderAmount)
        val tvStatus: TextView     = view.findViewById(R.id.tvOrderStatus)
        val btnQR: TextView        = view.findViewById(R.id.btnViewQR)
        val btnReorder: TextView   = view.findViewById(R.id.btnReorder)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) = ViewHolder(
        LayoutInflater.from(parent.context).inflate(R.layout.item_order_card, parent, false)
    )

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val order = orders[position]
        val ctx   = holder.itemView.context

        holder.tvOrderId.text  = "Order #${order.id}"
        holder.tvStore.text    = "${order.storeName} · ${order.date}"
        holder.tvItems.text    = "${order.itemCount} items"
        holder.tvAmount.text   = "₹${order.totalAmount.toInt()} paid"

        when (order.status) {
            OrderStatus.COMPLETED -> {
                holder.tvStatus.text = "✅ Completed"
                holder.tvStatus.setTextColor(ContextCompat.getColor(ctx, R.color.green_open))
                holder.btnQR.visibility      = View.VISIBLE
                holder.btnReorder.visibility = View.VISIBLE
            }
            OrderStatus.ACTIVE -> {
                holder.tvStatus.text = "🔄 Active"
                holder.tvStatus.setTextColor(Color.parseColor("#FF6500"))
                holder.btnQR.visibility      = View.GONE
                holder.btnReorder.visibility = View.GONE
            }
            OrderStatus.CANCELLED -> {
                holder.tvStatus.text = "❌ Cancelled"
                holder.tvStatus.setTextColor(ContextCompat.getColor(ctx, R.color.red_cancel))
                holder.tvAmount.text = "₹0 (Refunded)"
                holder.tvAmount.setTextColor(ContextCompat.getColor(ctx, R.color.red_cancel))
                holder.btnQR.visibility      = View.GONE
                holder.btnReorder.visibility = View.GONE
            }
        }

        val clickListener = View.OnClickListener {
            if (order.status != OrderStatus.CANCELLED) {
                ctx.startActivity(Intent(ctx, QRExitPassActivity::class.java).apply {
                    putExtra("ORDER_ID", order.id)
                    putExtra("AMOUNT", order.totalAmount)
                    putExtra("STORE", order.storeName)
                    putExtra("ITEMS", order.itemCount)
                    putExtra("QR_CODE", order.qrCode)
                })
            }
        }
        holder.itemView.setOnClickListener(clickListener)
        holder.btnQR.setOnClickListener(clickListener)
    }

    override fun getItemCount() = orders.size
}
