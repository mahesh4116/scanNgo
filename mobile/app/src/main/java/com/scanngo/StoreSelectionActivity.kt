package com.scanngo

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Canvas
import android.location.Location
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import com.google.android.gms.maps.CameraUpdateFactory
import com.google.android.gms.maps.GoogleMap
import com.google.android.gms.maps.OnMapReadyCallback
import com.google.android.gms.maps.SupportMapFragment
import com.google.android.gms.maps.model.*
import com.google.android.material.bottomsheet.BottomSheetBehavior
import com.scanngo.adapters.StoreAdapter
import com.scanngo.data.SessionManager
import com.scanngo.models.CartRepository
import com.scanngo.models.StoreItem
import com.scanngo.repository.StoreRepository
import kotlinx.coroutines.launch

class StoreSelectionActivity : AppCompatActivity(), OnMapReadyCallback {

    private val storeRepository = StoreRepository()
    private lateinit var googleMap: GoogleMap
    private lateinit var fusedLocationClient: FusedLocationProviderClient

    private lateinit var rv: RecyclerView
    private lateinit var etSearchStore: EditText
    private lateinit var cardLoading: View
    private lateinit var btnContinueShopping: TextView
    private lateinit var tvLocationDetails: TextView
    private lateinit var tvSheetTitle: TextView
    private lateinit var tvSelectedStoreLabel: TextView
    private lateinit var btnToggleMapTheme: ImageView

    private val allStoreItems = mutableListOf<StoreItem>()
    private val displayedStoreItems = mutableListOf<StoreItem>()
    private val storeCoordinatesMap = mutableMapOf<String, LatLng>()
    private val markersMap = mutableMapOf<String, Marker>()
    
    private var selectedStore: StoreItem? = null
    private var currentLatLng: LatLng? = null
    private var isMapDarkMode = false

    private lateinit var storeAdapter: StoreAdapter
    private lateinit var bottomSheetBehavior: BottomSheetBehavior<LinearLayout>

    companion object {
        private const val LOCATION_PERMISSION_REQ_CODE = 1001
        private val FALLBACK_LOCATION = LatLng(12.9716, 77.5946) // Indiranagar, Bengaluru
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_store_selection)

        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)

        // Initialize views
        rv = findViewById(R.id.rvStores)
        etSearchStore = findViewById(R.id.etSearchStore)
        cardLoading = findViewById(R.id.cardLoading)
        btnContinueShopping = findViewById(R.id.btnContinueShopping)
        tvLocationDetails = findViewById(R.id.tvLocationDetails)
        tvSheetTitle = findViewById(R.id.tvSheetTitle)
        tvSelectedStoreLabel = findViewById(R.id.tvSelectedStoreLabel)
        btnToggleMapTheme = findViewById(R.id.btnToggleMapTheme)

        // RecyclerView setup
        rv.layoutManager = LinearLayoutManager(this)
        storeAdapter = StoreAdapter(displayedStoreItems) { store ->
            onStoreCardSelected(store)
        }
        rv.adapter = storeAdapter

        // BottomSheet behavior setup
        val bottomSheet = findViewById<LinearLayout>(R.id.bottomSheetStores)
        bottomSheetBehavior = BottomSheetBehavior.from(bottomSheet)

        // Map setup
        val mapFragment = supportFragmentManager.findFragmentById(R.id.map) as SupportMapFragment
        mapFragment.getMapAsync(this)

        // Click listeners
        findViewById<View>(R.id.btnBack).setOnClickListener { finish() }

        btnToggleMapTheme.setOnClickListener {
            toggleMapTheme()
        }

        findViewById<View>(R.id.fabMyLocation).setOnClickListener {
            checkLocationPermission()
        }

        btnContinueShopping.setOnClickListener {
            confirmStoreSelection()
        }

        // Search text watcher
        etSearchStore.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                filterStores(s.toString())
            }
            override fun afterTextChanged(s: Editable?) {}
        })
    }

    override fun onMapReady(map: GoogleMap) {
        googleMap = map
        googleMap.uiSettings.isZoomControlsEnabled = false
        googleMap.uiSettings.isMapToolbarEnabled = false

        // Custom marker click listener
        googleMap.setOnMarkerClickListener { marker ->
            val storeId = marker.tag as? String
            if (storeId != null) {
                val store = displayedStoreItems.find { it.id == storeId }
                if (store != null) {
                    onStoreCardSelected(store)
                    // Highlight selected position in RecyclerView
                    storeAdapter.selectStoreById(store.id)
                    val index = displayedStoreItems.indexOf(store)
                    if (index != -1) {
                        rv.smoothScrollToPosition(index)
                    }
                }
            }
            false
        }

        checkLocationPermission()
    }

    private fun checkLocationPermission() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
            != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
                LOCATION_PERMISSION_REQ_CODE
            )
        } else {
            onLocationPermissionGranted()
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == LOCATION_PERMISSION_REQ_CODE) {
            if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                onLocationPermissionGranted()
            } else {
                Toast.makeText(this, "Location permission denied. Using default location.", Toast.LENGTH_SHORT).show()
                onLocationPermissionFallback()
            }
        }
    }

    private fun onLocationPermissionGranted() {
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
            == PackageManager.PERMISSION_GRANTED) {
            googleMap.isMyLocationEnabled = true
            googleMap.uiSettings.isMyLocationButtonEnabled = false

            cardLoading.visibility = View.VISIBLE
            fusedLocationClient.lastLocation.addOnSuccessListener { location: Location? ->
                if (location != null) {
                    currentLatLng = LatLng(location.latitude, location.longitude)
                    tvLocationDetails.text = "GPS Location: ${String.format("%.4f", location.latitude)}, ${String.format("%.4f", location.longitude)}"
                    googleMap.animateCamera(CameraUpdateFactory.newLatLngZoom(currentLatLng!!, 14f))
                    loadStores(location.latitude, location.longitude)
                } else {
                    onLocationPermissionFallback()
                }
            }.addOnFailureListener {
                onLocationPermissionFallback()
            }
        }
    }

    private fun onLocationPermissionFallback() {
        currentLatLng = FALLBACK_LOCATION
        tvLocationDetails.text = "Location: Indiranagar, Bengaluru (Default)"
        googleMap.animateCamera(CameraUpdateFactory.newLatLngZoom(FALLBACK_LOCATION, 13f))
        loadStores(FALLBACK_LOCATION.latitude, FALLBACK_LOCATION.longitude)
    }

    private fun loadStores(latitude: Double, longitude: Double) {
        cardLoading.visibility = View.VISIBLE
        lifecycleScope.launch {
            val result = storeRepository.getNearbyStores(latitude, longitude)
            cardLoading.visibility = View.GONE
            if (result.isSuccess) {
                var storeResponses = result.getOrNull() ?: emptyList()
                
                if (storeResponses.isEmpty()) {
                    val fallbackResult = storeRepository.getNearbyStores(FALLBACK_LOCATION.latitude, FALLBACK_LOCATION.longitude)
                    if (fallbackResult.isSuccess && !fallbackResult.getOrNull().isNullOrEmpty()) {
                        storeResponses = fallbackResult.getOrNull()!!
                        tvLocationDetails.text = "Location: Bengaluru (Default)"
                        googleMap.animateCamera(CameraUpdateFactory.newLatLngZoom(FALLBACK_LOCATION, 13f))
                        Toast.makeText(this@StoreSelectionActivity, "No stores found nearby. Showing stores in Bengaluru.", Toast.LENGTH_LONG).show()
                    }
                }

                allStoreItems.clear()
                storeCoordinatesMap.clear()

                allStoreItems.addAll(storeResponses.map { response ->
                    val distKm = response.distance_km ?: 0.5
                    val travelTimeMins = Math.max(1, Math.round(distKm * 2.5).toInt())
                    
                    storeCoordinatesMap[response.id] = LatLng(response.latitude, response.longitude)

                    StoreItem(
                        id = response.id,
                        name = response.store_name,
                        area = response.city,
                        distance = if (response.distance_km != null) "${response.distance_km} km away (${travelTimeMins} mins drive)" else "450 m away (2 mins drive)",
                        rating = "4.7",
                        closingTime = response.closing_time,
                        isOpen = response.status.lowercase() == "open" || response.status.lowercase() == "active",
                        tags = listOf("Grocery", "Fresh", "Snacks")
                    )
                })

                filterStores(etSearchStore.text.toString())

                // Auto-select nearest store if none selected
                if (selectedStore == null && displayedStoreItems.isNotEmpty()) {
                    onStoreCardSelected(displayedStoreItems.first())
                }
            } else {
                Toast.makeText(
                    this@StoreSelectionActivity,
                    "Failed to load stores: ${result.exceptionOrNull()?.message}",
                    Toast.LENGTH_LONG
                ).show()
            }
        }
    }

    private fun filterStores(query: String) {
        val filtered = if (query.isBlank()) {
            allStoreItems
        } else {
            allStoreItems.filter {
                it.name.contains(query, ignoreCase = true) ||
                it.area.contains(query, ignoreCase = true)
            }
        }

        displayedStoreItems.clear()
        displayedStoreItems.addAll(filtered)
        storeAdapter.notifyDataSetChanged()

        tvSheetTitle.text = "Nearby Stores (${displayedStoreItems.size})"

        updateMapMarkers()
    }

    private fun updateMapMarkers() {
        // Remove old markers
        for (marker in markersMap.values) {
            marker.remove()
        }
        markersMap.clear()

        // Add new markers
        val customMarkerIcon = bitmapDescriptorFromVector(this, R.drawable.ic_store_marker)

        for (store in displayedStoreItems) {
            val coords = storeCoordinatesMap[store.id]
            if (coords != null) {
                val markerOptions = MarkerOptions()
                    .position(coords)
                    .title(store.name)
                    .snippet(store.distance)
                    .icon(customMarkerIcon)
                
                val marker = googleMap.addMarker(markerOptions)
                if (marker != null) {
                    marker.tag = store.id
                    markersMap[store.id] = marker
                }
            }
        }
    }

    private fun onStoreCardSelected(store: StoreItem) {
        selectedStore = store
        tvSelectedStoreLabel.text = store.name

        // Center map on selected store and show info window
        val coords = storeCoordinatesMap[store.id]
        if (coords != null) {
            googleMap.animateCamera(CameraUpdateFactory.newLatLngZoom(coords, 15f))
            val marker = markersMap[store.id]
            marker?.showInfoWindow()
        }
    }

    private fun toggleMapTheme() {
        isMapDarkMode = !isMapDarkMode
        if (isMapDarkMode) {
            btnToggleMapTheme.setImageResource(R.drawable.ic_sun)
            try {
                val success = googleMap.setMapStyle(
                    MapStyleOptions.loadRawResourceStyle(this, R.raw.map_style_dark)
                )
                if (!success) {
                    Toast.makeText(this, "Map style failed to load", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        } else {
            btnToggleMapTheme.setImageResource(R.drawable.ic_moon)
            googleMap.setMapStyle(null)
        }
    }

    private fun confirmStoreSelection() {
        val selected = selectedStore ?: return
        val currentStore = AppState.selectedStore
        
        if (currentStore != null && currentStore.id != selected.id) {
            lifecycleScope.launch {
                val repository = CartRepository(this@StoreSelectionActivity)
                val currentCartItems = repository.getCartForStoreSync(currentStore.id)
                if (currentCartItems.isNotEmpty()) {
                    AlertDialog.Builder(this@StoreSelectionActivity)
                        .setTitle("Change Store?")
                        .setMessage("Changing store will clear your current cart.")
                        .setPositiveButton("Continue") { _, _ ->
                            lifecycleScope.launch {
                                repository.clearCartForStore(currentStore.id)
                                saveStoreAndFinish(selected)
                            }
                        }
                        .setNegativeButton("Cancel") { dialog, _ ->
                            dialog.dismiss()
                        }
                        .show()
                } else {
                    saveStoreAndFinish(selected)
                }
            }
        } else {
            saveStoreAndFinish(selected)
        }
    }

    private fun saveStoreAndFinish(selected: StoreItem) {
        AppState.selectedStore = selected
        
        // Save to SessionManager
        lifecycleScope.launch {
            val storeJson = com.google.gson.Gson().toJson(selected)
            SessionManager.saveSelectedStore(storeJson)
            Toast.makeText(this@StoreSelectionActivity, "Store selected: ${selected.name}", Toast.LENGTH_SHORT).show()
            finish()
        }
    }

    private fun bitmapDescriptorFromVector(context: Context, vectorResId: Int): BitmapDescriptor {
        val vectorDrawable = ContextCompat.getDrawable(context, vectorResId)!!
        vectorDrawable.setBounds(0, 0, vectorDrawable.intrinsicWidth, vectorDrawable.intrinsicHeight)
        val bitmap = Bitmap.createBitmap(vectorDrawable.intrinsicWidth, vectorDrawable.intrinsicHeight, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        vectorDrawable.draw(canvas)
        return BitmapDescriptorFactory.fromBitmap(bitmap)
    }
}
