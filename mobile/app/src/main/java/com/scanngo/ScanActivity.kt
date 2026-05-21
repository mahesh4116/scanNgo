package com.scanngo

import android.animation.ObjectAnimator
import android.animation.ValueAnimator
import android.content.Context
import android.content.Intent
import coil.load
import android.content.pm.PackageManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.os.Bundle
import android.os.VibrationEffect
import android.os.Vibrator
import android.view.View
import android.widget.EditText
import android.widget.ImageButton
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.widget.AppCompatButton
import androidx.camera.core.Camera
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.ImageProxy
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.cardview.widget.CardView
import androidx.core.content.ContextCompat
import androidx.lifecycle.ViewModelProvider
import com.google.android.material.snackbar.Snackbar
import com.google.mlkit.vision.barcode.BarcodeScanner
import com.google.mlkit.vision.barcode.BarcodeScannerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.common.InputImage
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

class ScanActivity : AppCompatActivity() {

    private lateinit var viewModel: ScanViewModel
    private lateinit var cameraExecutor: ExecutorService
    
    private var camera: Camera? = null
    private var isTorchOn = false
    private var isScanningPaused = false
    private var currentQty = 1
    private var currentActiveProduct: DummyProduct? = null

    // UI elements
    private lateinit var previewView: PreviewView
    private lateinit var viewViewfinder: View
    private lateinit var viewScanLine: View
    private lateinit var btnFlashlight: ImageButton
    private lateinit var btnBack: ImageButton
    private lateinit var cardProductPopup: CardView
    private lateinit var cardManualInput: CardView
    private lateinit var etBarcodeSim: EditText
    
    // Popup views
    private lateinit var tvPopupCategory: TextView
    private lateinit var ivPopupProductImage: ImageView
    private lateinit var tvPopupProductName: TextView
    private lateinit var tvPopupWeight: TextView
    private lateinit var tvPopupPrice: TextView
    private lateinit var tvPopupQuantity: TextView
    private lateinit var btnPopupMinus: AppCompatButton
    private lateinit var btnPopupPlus: AppCompatButton
    private lateinit var btnPopupAddToCart: AppCompatButton

    private var scanLineAnimator: ObjectAnimator? = null

    // Permission launcher
    private val requestPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) {
            startCamera()
        } else {
            Toast.makeText(this, "Camera permission is required to scan barcodes", Toast.LENGTH_LONG).show()
            finish()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        val isMerchantScan = intent.getBooleanExtra("IS_MERCHANT_SCAN", false)
        // Store Selection Validation Check on startup
        if (!isMerchantScan && AppState.selectedStore == null) {
            Toast.makeText(this, "Please select nearest store first", Toast.LENGTH_LONG).show()
            startActivity(Intent(this, StoreSelectionActivity::class.java))
            finish()
            return
        }

        setContentView(R.layout.activity_scan)

        viewModel = ViewModelProvider(this)[ScanViewModel::class.java]
        cameraExecutor = Executors.newSingleThreadExecutor()

        initViews()
        setupListeners()
        setupObservers()
        startLaserAnimation()
        checkCameraPermissions()
    }

    private fun handleBarcodeDetected(barcode: String) {
        val isMerchantScan = intent.getBooleanExtra("IS_MERCHANT_SCAN", false)
        if (isMerchantScan) {
            if (!isScanningPaused) {
                isScanningPaused = true
                triggerVibrateAndBeep()
                val resultIntent = Intent().apply {
                    putExtra("SCANNED_BARCODE", barcode)
                }
                setResult(RESULT_OK, resultIntent)
                finish()
            }
        } else {
            viewModel.onBarcodeScanned(barcode)
        }
    }

    private fun initViews() {
        previewView = findViewById(R.id.previewView)
        viewViewfinder = findViewById(R.id.viewViewfinder)
        viewScanLine = findViewById(R.id.viewScanLine)
        btnFlashlight = findViewById(R.id.btnFlashlight)
        btnBack = findViewById(R.id.btnBack)
        cardProductPopup = findViewById(R.id.cardProductPopup)
        cardManualInput = findViewById(R.id.cardManualInput)
        etBarcodeSim = findViewById(R.id.etBarcodeSim)

        tvPopupCategory = findViewById(R.id.tvPopupCategory)
        ivPopupProductImage = findViewById(R.id.ivPopupProductImage)
        tvPopupProductName = findViewById(R.id.tvPopupProductName)
        tvPopupWeight = findViewById(R.id.tvPopupWeight)
        tvPopupPrice = findViewById(R.id.tvPopupPrice)
        tvPopupQuantity = findViewById(R.id.tvPopupQuantity)
        btnPopupMinus = findViewById(R.id.btnPopupMinus)
        btnPopupPlus = findViewById(R.id.btnPopupPlus)
        btnPopupAddToCart = findViewById(R.id.btnPopupAddToCart)
    }

    private fun setupListeners() {
        btnBack.setOnClickListener { finish() }

        btnFlashlight.setOnClickListener {
            toggleFlashlight()
        }

        findViewById<AppCompatButton>(R.id.btnSimulateScan).setOnClickListener {
            val barcode = etBarcodeSim.text.toString().trim()
            if (barcode.isNotEmpty()) {
                handleBarcodeDetected(barcode)
                etBarcodeSim.text.clear()
            } else {
                Toast.makeText(this, "Please enter a valid barcode to test", Toast.LENGTH_SHORT).show()
            }
        }

        findViewById<ImageButton>(R.id.btnDismissPopup).setOnClickListener {
            viewModel.clearProduct()
        }

        btnPopupMinus.setOnClickListener {
            if (currentQty > 1) {
                currentQty--
                tvPopupQuantity.text = currentQty.toString()
            }
        }

        btnPopupPlus.setOnClickListener {
            if (currentQty < 99) {
                currentQty++
                tvPopupQuantity.text = currentQty.toString()
            }
        }

        btnPopupAddToCart.setOnClickListener {
            currentActiveProduct?.let { product ->
                viewModel.addToCart(product, currentQty)
            }
        }
    }

    private fun setupObservers() {
        viewModel.scannedProduct.observe(this) { product ->
            if (product != null) {
                isScanningPaused = true
                currentActiveProduct = product
                currentQty = 1
                tvPopupQuantity.text = "1"
                
                tvPopupCategory.text = product.category
                tvPopupProductName.text = product.name
                tvPopupWeight.text = product.weight
                tvPopupPrice.text = "₹${product.price.toInt()}"
                ivPopupProductImage.load(product.imageUrl) {
                    placeholder(R.drawable.img_hero_poster)
                    error(R.drawable.img_hero_poster)
                }
                
                triggerVibrateAndBeep()
                cardProductPopup.visibility = View.VISIBLE
                cardManualInput.visibility = View.GONE
            } else {
                cardProductPopup.visibility = View.GONE
                cardManualInput.visibility = View.VISIBLE
                currentActiveProduct = null
                // Resume scanning shortly
                previewView.postDelayed({
                    isScanningPaused = false
                }, 1500)
            }
        }

        viewModel.scanError.observe(this) { error ->
            if (error != null) {
                Toast.makeText(this, error, Toast.LENGTH_LONG).show()
                viewModel.clearError()
                // Resume scanning shortly
                isScanningPaused = true
                previewView.postDelayed({
                    isScanningPaused = false
                }, 2000)
            }
        }

        viewModel.cartAdditionSuccess.observe(this) { msg ->
            if (msg != null) {
                val rootView = findViewById<View>(android.R.id.content)
                Snackbar.make(rootView, msg, Snackbar.LENGTH_LONG)
                    .setAction("View Cart") {
                        startActivity(Intent(this, CartActivity::class.java))
                    }
                    .show()
                viewModel.clearCartSuccess()
            }
        }
    }

    private fun checkCameraPermissions() {
        if (ContextCompat.checkSelfPermission(this, android.Manifest.permission.CAMERA)
            == PackageManager.PERMISSION_GRANTED
        ) {
            startCamera()
        } else {
            requestPermissionLauncher.launch(android.Manifest.permission.CAMERA)
        }
    }

    private fun startCamera() {
        val cameraProviderFuture = ProcessCameraProvider.getInstance(this)
        cameraProviderFuture.addListener({
            val cameraProvider = cameraProviderFuture.get()

            val preview = Preview.Builder().build().also {
                it.setSurfaceProvider(previewView.surfaceProvider)
            }

            val options = BarcodeScannerOptions.Builder()
                .setBarcodeFormats(
                    Barcode.FORMAT_EAN_13,
                    Barcode.FORMAT_EAN_8,
                    Barcode.FORMAT_UPC_A,
                    Barcode.FORMAT_UPC_E,
                    Barcode.FORMAT_QR_CODE
                )
                .build()
            val barcodeScanner = BarcodeScanning.getClient(options)

            val imageAnalysis = ImageAnalysis.Builder()
                .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                .build()

            imageAnalysis.setAnalyzer(cameraExecutor, BarcodeAnalyzer(barcodeScanner) { barcode ->
                if (!isScanningPaused) {
                    runOnUiThread {
                        handleBarcodeDetected(barcode)
                    }
                }
            })

            val cameraSelector = CameraSelector.DEFAULT_BACK_CAMERA

            try {
                cameraProvider.unbindAll()
                camera = cameraProvider.bindToLifecycle(
                    this, cameraSelector, preview, imageAnalysis
                )
            } catch (e: Exception) {
                Toast.makeText(this, "Failed to bind camera: ${e.message}", Toast.LENGTH_SHORT).show()
            }

        }, ContextCompat.getMainExecutor(this))
    }

    private fun toggleFlashlight() {
        if (camera?.cameraInfo?.hasFlashUnit() == true) {
            isTorchOn = !isTorchOn
            camera?.cameraControl?.enableTorch(isTorchOn)
            btnFlashlight.setImageResource(if (isTorchOn) R.drawable.ic_bolt else R.drawable.ic_bolt)
            btnFlashlight.imageTintList = android.content.res.ColorStateList.valueOf(
                ContextCompat.getColor(this, if (isTorchOn) R.color.orange_primary else android.R.color.white)
            )
        } else {
            Toast.makeText(this, "Flashlight unavailable", Toast.LENGTH_SHORT).show()
        }
    }

    private fun startLaserAnimation() {
        viewViewfinder.post {
            val viewfinderHeight = viewViewfinder.height.toFloat()
            scanLineAnimator = ObjectAnimator.ofFloat(
                viewScanLine,
                "translationY",
                0f,
                viewfinderHeight
            ).apply {
                duration = 2000
                repeatMode = ValueAnimator.REVERSE
                repeatCount = ValueAnimator.INFINITE
            }
            scanLineAnimator?.start()
        }
    }

    private fun triggerVibrateAndBeep() {
        // Vibrate
        try {
            val vibrator = getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                val vibratorManager = getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? android.os.VibratorManager
                vibratorManager?.defaultVibrator?.vibrate(VibrationEffect.createOneShot(100, VibrationEffect.DEFAULT_AMPLITUDE))
            } else {
                @Suppress("DEPRECATION")
                vibrator.vibrate(100)
            }
        } catch (e: Exception) {
            // Silence vibration errors
        }

        // Tone Generator beep
        try {
            val toneGenerator = ToneGenerator(AudioManager.STREAM_MUSIC, 100)
            toneGenerator.startTone(ToneGenerator.TONE_PROP_BEEP, 120)
        } catch (e: Exception) {
            // Silence audio tone errors
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        scanLineAnimator?.cancel()
        cameraExecutor.shutdown()
    }

    @androidx.camera.core.ExperimentalGetImage
    private class BarcodeAnalyzer(
        private val barcodeScanner: BarcodeScanner,
        private val onBarcodeDetected: (String) -> Unit
    ) : ImageAnalysis.Analyzer {

        override fun analyze(imageProxy: ImageProxy) {
            val mediaImage = imageProxy.image
            if (mediaImage != null) {
                val image = InputImage.fromMediaImage(mediaImage, imageProxy.imageInfo.rotationDegrees)
                barcodeScanner.process(image)
                    .addOnSuccessListener { barcodes ->
                        for (barcode in barcodes) {
                            val rawValue = barcode.rawValue
                            if (rawValue != null) {
                                onBarcodeDetected(rawValue)
                                break
                            }
                        }
                    }
                    .addOnFailureListener {
                        // Ignore frame failures
                    }
                    .addOnCompleteListener {
                        imageProxy.close()
                    }
            } else {
                imageProxy.close()
            }
        }
    }
}
