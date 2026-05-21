package com.scanngo.adapters

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.RecyclerView
import coil.load
import com.scanngo.R
import com.scanngo.models.CartEntity

class CartAdapter(
    private val onQtyChanged: (CartEntity, Int) -> Unit,
    private val onDeleteRequested: (CartEntity) -> Unit
) : RecyclerView.Adapter<CartAdapter.ViewHolder>() {

    private var items = emptyList<CartEntity>()

    fun submitList(newItems: List<CartEntity>) {
        val diffCallback = CartDiffCallback(this.items, newItems)
        val diffResult = DiffUtil.calculateDiff(diffCallback)
        this.items = newItems
        diffResult.dispatchUpdatesTo(this)
    }

    fun getItemAt(position: Int): CartEntity {
        return items[position]
    }

    inner class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val ivProductImage: ImageView = view.findViewById(R.id.ivCartItemImage)
        val tvName: TextView          = view.findViewById(R.id.tvCartItemName)
        val tvWeight: TextView        = view.findViewById(R.id.tvCartItemWeight)
        val tvPrice: TextView         = view.findViewById(R.id.tvCartItemPrice)
        val tvQty: TextView           = view.findViewById(R.id.tvCartItemQty)
        val btnMinus: TextView        = view.findViewById(R.id.btnMinus)
        val btnPlus: TextView         = view.findViewById(R.id.btnPlus)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) = ViewHolder(
        LayoutInflater.from(parent.context).inflate(R.layout.item_cart_item, parent, false)
    )

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val item = items[position]
        holder.tvName.text = item.productName
        holder.tvWeight.text = "${item.productCategory} · ₹${item.productPrice.toInt()} each"
        holder.tvPrice.text = "₹${(item.productPrice * item.quantity).toInt()}"
        holder.tvQty.text = item.quantity.toString()
        
        holder.ivProductImage.load(item.productImage) {
            placeholder(R.drawable.img_hero_poster)
            error(R.drawable.img_hero_poster)
        }



        holder.btnMinus.setOnClickListener {
            if (item.quantity > 1) {
                onQtyChanged(item, item.quantity - 1)
            } else {
                onDeleteRequested(item)
            }
        }
        holder.btnPlus.setOnClickListener {
            onQtyChanged(item, item.quantity + 1)
        }
    }

    override fun getItemCount() = items.size

    class CartDiffCallback(
        private val oldList: List<CartEntity>,
        private val newList: List<CartEntity>
    ) : DiffUtil.Callback() {
        override fun getOldListSize() = oldList.size
        override fun getNewListSize() = newList.size
        override fun areItemsTheSame(oldPos: Int, newPos: Int) =
            oldList[oldPos].id == newList[newPos].id
        override fun areContentsTheSame(oldPos: Int, newPos: Int) =
            oldList[oldPos] == newList[newPos]
    }
}
