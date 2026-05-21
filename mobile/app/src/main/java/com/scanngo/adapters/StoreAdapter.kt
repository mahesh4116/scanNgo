package com.scanngo.adapters

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.cardview.widget.CardView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.R
import com.scanngo.models.StoreItem

class StoreAdapter(
    private val stores: List<StoreItem>,
    private val onStoreSelected: (StoreItem) -> Unit
) : RecyclerView.Adapter<StoreAdapter.ViewHolder>() {

    private var selectedPosition = 0

    inner class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val card: CardView          = view.findViewById(R.id.cardStore)
        val tvName: TextView        = view.findViewById(R.id.tvStoreName)
        val tvDistance: TextView    = view.findViewById(R.id.tvStoreDistance)
        val tvStatus: TextView      = view.findViewById(R.id.tvStoreStatus)
        val tvClosing: TextView     = view.findViewById(R.id.tvStoreClosing)
        val tvRating: TextView      = view.findViewById(R.id.tvStoreRating)
        val btnSelect: TextView     = view.findViewById(R.id.btnSelectStore)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) = ViewHolder(
        LayoutInflater.from(parent.context).inflate(R.layout.item_store_card, parent, false)
    )

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val store = stores[position]
        val ctx   = holder.itemView.context

        holder.tvName.text     = store.name
        holder.tvDistance.text = "📍 ${store.distance}"
        holder.tvRating.text   = "⭐ ${store.rating}"
        holder.tvClosing.text  = "Closes at ${store.closingTime}"

        if (store.isOpen) {
            holder.tvStatus.text = "● Open"
            holder.tvStatus.setTextColor(ContextCompat.getColor(ctx, R.color.green_open))
        } else {
            holder.tvStatus.text = "● Closed"
            holder.tvStatus.setTextColor(ContextCompat.getColor(ctx, R.color.red_cancel))
        }

        val isSelected = position == selectedPosition
        holder.card.cardElevation = if (isSelected) 8f else 2f
        holder.itemView.background = if (isSelected)
            ContextCompat.getDrawable(ctx, R.drawable.bg_store_card_selected)
        else
            ContextCompat.getDrawable(ctx, R.drawable.bg_store_card_normal)

        holder.btnSelect.text = if (isSelected) "✓ Selected" else "Select"
        holder.btnSelect.setBackgroundResource(
            if (isSelected) R.drawable.bg_pill_green else R.drawable.bg_pill_orange
        )

        holder.btnSelect.setOnClickListener {
            val prev = selectedPosition
            selectedPosition = holder.bindingAdapterPosition
            notifyItemChanged(prev)
            notifyItemChanged(selectedPosition)
            onStoreSelected(store)
        }

        holder.card.setOnClickListener {
            holder.btnSelect.performClick()
        }
    }

    override fun getItemCount() = stores.size

    fun selectStoreById(storeId: String) {
        val index = stores.indexOfFirst { it.id == storeId }
        if (index != -1 && index != selectedPosition) {
            val prev = selectedPosition
            selectedPosition = index
            notifyItemChanged(prev)
            notifyItemChanged(selectedPosition)
        }
    }
}
