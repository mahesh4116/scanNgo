package com.scanngo.adapters

import android.graphics.Color
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import coil.load
import com.scanngo.R
import com.scanngo.network.dto.ProductResponse

class InventoryAdapter(
    private var productList: List<ProductResponse>,
    private val onItemClick: (ProductResponse) -> Unit
) : RecyclerView.Adapter<InventoryAdapter.InventoryViewHolder>() {

    class InventoryViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        val ivProductImage: ImageView = itemView.findViewById(R.id.ivProductImage)
        val tvProductName: TextView = itemView.findViewById(R.id.tvProductName)
        val tvProductCategoryBarcode: TextView = itemView.findViewById(R.id.tvProductCategoryBarcode)
        val tvProductPrice: TextView = itemView.findViewById(R.id.tvProductPrice)
        val tvStockStatus: TextView = itemView.findViewById(R.id.tvStockStatus)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): InventoryViewHolder {
        val view = LayoutInflater.from(parent.context).inflate(R.layout.item_inventory_product, parent, false)
        return InventoryViewHolder(view)
    }

    override fun onBindViewHolder(holder: InventoryViewHolder, position: Int) {
        val product = productList[position]
        holder.tvProductName.text = product.product_name
        holder.tvProductCategoryBarcode.text = "${product.category} | ${product.barcode}"
        holder.tvProductPrice.text = "₹${product.price} (MRP ₹${product.mrp})"

        // Bind image and handle tint/padding dynamically
        if (!product.product_image.isNullOrBlank()) {
            holder.ivProductImage.imageTintList = null
            holder.ivProductImage.setPadding(0, 0, 0, 0)
            holder.ivProductImage.scaleType = ImageView.ScaleType.CENTER_CROP
            holder.ivProductImage.load(product.product_image) {
                placeholder(R.drawable.storefront_illustration)
                error(R.drawable.storefront_illustration)
            }
        } else {
            holder.ivProductImage.imageTintList = android.content.res.ColorStateList.valueOf(Color.parseColor("#FF8C00"))
            holder.ivProductImage.setPadding(8, 8, 8, 8)
            holder.ivProductImage.scaleType = ImageView.ScaleType.FIT_CENTER
            holder.ivProductImage.setImageResource(R.drawable.storefront_illustration)
        }

        // Stock status coloring
        val qty = product.stock_quantity
        val context = holder.itemView.context
        if (qty <= 0) {
            holder.tvStockStatus.text = "Out of Stock"
            holder.tvStockStatus.setBackgroundResource(R.drawable.bg_pill_red)
            holder.tvStockStatus.setTextColor(Color.WHITE)
        } else if (qty < 10) {
            holder.tvStockStatus.text = "Low Stock: $qty"
            holder.tvStockStatus.setBackgroundResource(R.drawable.bg_pill_orange)
            holder.tvStockStatus.setTextColor(Color.WHITE)
        } else {
            holder.tvStockStatus.text = "In Stock: $qty"
            holder.tvStockStatus.setBackgroundResource(R.drawable.bg_pill_green)
            holder.tvStockStatus.setTextColor(Color.WHITE)
        }

        holder.itemView.setOnClickListener {
            onItemClick(product)
        }
    }

    override fun getItemCount(): Int = productList.size

    fun updateData(newList: List<ProductResponse>) {
        productList = newList
        notifyDataSetChanged()
    }
}

