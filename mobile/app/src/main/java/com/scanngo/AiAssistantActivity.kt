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
import com.google.ai.client.generativeai.type.Content
import com.google.ai.client.generativeai.type.content
import com.scanngo.adapters.ChatAdapter
import com.scanngo.models.ChatMessage
import com.scanngo.services.GeminiApiService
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
    private lateinit var geminiService: GeminiApiService

    private val messages = mutableListOf<ChatMessage>()
    private val conversationHistory = mutableListOf<Content>()

    // Debounce job — cancels if user types again quickly
    private var debounceJob: Job? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_ai_assistant)

        geminiService = GeminiApiService(getString(R.string.gemini_api_key))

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
        if (geminiService.isBusy) {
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

        lifecycleScope.launch {
            val result = geminiService.sendChatMessage(
                history = conversationHistory.toList(),
                userMessage = msgText
            )

            setUiLoading(false)

            result.fold(
                onSuccess = { response ->
                    chatAdapter.addMessage(ChatMessage(response, isUser = false))
                    scrollToBottom()

                    // Update multi-turn history
                    conversationHistory.add(content("user")  { text(msgText) })
                    conversationHistory.add(content("model") { text(response) })
                    // Cap at last 10 turns to keep token usage low
                    while (conversationHistory.size > 10) conversationHistory.removeAt(0)
                },
                onFailure = { error ->
                    chatAdapter.addMessage(ChatMessage(error.message ?: "Unknown error", isUser = false))
                    scrollToBottom()
                }
            )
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
