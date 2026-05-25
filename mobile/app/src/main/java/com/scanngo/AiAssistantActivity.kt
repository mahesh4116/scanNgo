package com.scanngo

import android.os.Bundle
import android.view.View
import android.view.inputmethod.EditorInfo
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.scanngo.adapters.ChatAdapter
import com.scanngo.models.ChatMessage
import com.scanngo.network.ApiClient
import com.scanngo.network.dto.AiChatRequest
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

class AiAssistantActivity : AppCompatActivity() {

    private lateinit var rvChat: RecyclerView
    private lateinit var etMessage: EditText
    private lateinit var ivSend: ImageView
    private lateinit var llTyping: LinearLayout
    private lateinit var tvAiStatus: TextView
    private lateinit var chatAdapter: ChatAdapter

    private val messages = mutableListOf<ChatMessage>()
    private var sessionId: String? = null
    private var isRequestInFlight = false

    // Debounce job — cancels if user types again quickly
    private var debounceJob: Job? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_ai_assistant)

        initViews()
        setupChat()
        setupClickListeners()
        sendWelcomeMessage()
    }

    private fun initViews() {
        rvChat       = findViewById(R.id.rvChat)
        etMessage    = findViewById(R.id.etMessage)
        ivSend       = findViewById(R.id.ivSend)
        llTyping     = findViewById(R.id.llTyping)
        tvAiStatus   = findViewById(R.id.tvAiStatus)
        findViewById<ImageView>(R.id.ivBack).setOnClickListener { finish() }
    }

    private fun setupChat() {
        chatAdapter = ChatAdapter(messages)
        rvChat.layoutManager = LinearLayoutManager(this).apply { stackFromEnd = true }
        rvChat.adapter = chatAdapter
    }

    private fun setupClickListeners() {
        ivSend.setOnClickListener { debouncedSend() }

        etMessage.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_SEND) { debouncedSend(); true } else false
        }

        // Quick-reply chips
        fun chip(id: Int, text: String) =
            findViewById<TextView>(id).setOnClickListener {
                etMessage.setText(text)
                debouncedSend()
            }
        chip(R.id.chipDeals, "Show me the best deals today")
        chip(R.id.chipCart,  "What's in my cart?")
        chip(R.id.chipScan,  "How do I scan a product?")
    }

    // ─── Debounce ────────────────────────────────────────────────────────────────

    /**
     * Cancels any pending send, waits 400 ms, then fires.
     * Prevents accidental double-taps from sending two requests.
     */
    private fun debouncedSend() {
        debounceJob?.cancel()
        debounceJob = lifecycleScope.launch {
            delay(400)
            sendMessage()
        }
    }

    // ─── Core send logic ─────────────────────────────────────────────────────────

    private fun sendMessage() {
        val msgText = etMessage.text.toString().trim()
        if (msgText.isEmpty()) return

        // Block duplicate sends while a request is in flight
        if (isRequestInFlight) {
            showTyping(false)
            chatAdapter.addMessage(ChatMessage("⏳ Still working on your last message — please wait!", isUser = false))
            scrollToBottom()
            return
        }

        // Add user bubble immediately
        chatAdapter.addMessage(ChatMessage(msgText, isUser = true))
        scrollToBottom()
        etMessage.setText("")

        setUiLoading(true)
        isRequestInFlight = true

        lifecycleScope.launch {
            try {
                val response = ApiClient.apiService.chatWithAi(
                    AiChatRequest(
                        message = msgText,
                        session_id = sessionId
                    )
                )

                setUiLoading(false)
                isRequestInFlight = false

                if (response.isSuccessful) {
                    val body = response.body()
                    if (body != null) {
                        sessionId = body.session_id
                        chatAdapter.addMessage(ChatMessage(body.response, isUser = false))
                    } else {
                        chatAdapter.addMessage(ChatMessage("❌ Empty response from server", isUser = false))
                    }
                } else {
                    val errorMsg = response.errorBody()?.string() ?: "Unknown error"
                    chatAdapter.addMessage(ChatMessage("❌ Server error: $errorMsg", isUser = false))
                }
            } catch (e: Exception) {
                setUiLoading(false)
                isRequestInFlight = false
                chatAdapter.addMessage(
                    ChatMessage(
                        "📡 Network error. Please check your connection and try again.",
                        isUser = false
                    )
                )
            }
            scrollToBottom()
        }
    }

    // ─── UI helpers ──────────────────────────────────────────────────────────────

    private fun sendWelcomeMessage() {
        chatAdapter.addMessage(
            ChatMessage(
                "👋 Hi! I'm ScanNGo AI. I can help you find products, check deals, " +
                "track orders, and answer any shopping questions. What can I help you with?",
                isUser = false
            )
        )
        scrollToBottom()
    }

    private fun setUiLoading(loading: Boolean) {
        ivSend.isEnabled        = !loading
        llTyping.visibility     = if (loading) View.VISIBLE else View.GONE
        tvAiStatus.text         = if (loading) "Thinking..." else "Online · Ready to help"
    }

    private fun showTyping(show: Boolean) {
        llTyping.visibility = if (show) View.VISIBLE else View.GONE
    }

    private fun scrollToBottom() {
        if (chatAdapter.itemCount > 0) rvChat.scrollToPosition(chatAdapter.itemCount - 1)
    }
}
