package com.scanngo.services

import com.google.ai.client.generativeai.GenerativeModel
import com.google.ai.client.generativeai.type.Content
import com.google.ai.client.generativeai.type.content
import com.google.ai.client.generativeai.type.generationConfig
import kotlinx.coroutines.delay

class GeminiApiService(private val apiKey: String) {

    // ─── Models ─────────────────────────────────────────────────────────────────

    private val chatModel = GenerativeModel(
        modelName = MODEL_NAME,
        apiKey = apiKey,
        generationConfig = generationConfig {
            temperature = 0.7f
            maxOutputTokens = 512   // reduced to save quota
            topP = 0.95f
        },
        systemInstruction = content { text(SHOPPING_ASSISTANT_PROMPT) }
    )

    private val productModel = GenerativeModel(
        modelName = MODEL_NAME,
        apiKey = apiKey,
        generationConfig = generationConfig {
            temperature = 0.2f
            maxOutputTokens = 256   // product JSON is short
            topP = 0.9f
        },
        systemInstruction = content { text(PRODUCT_AGENT_PROMPT) }
    )

    // ─── Rate-limit / Anti-spam guard ────────────────────────────────────────────

    private var lastRequestTime = 0L
    private var isRequestInFlight = false

    // ─── Response cache (exact message → AI response) ────────────────────────────

    private val responseCache = LinkedHashMap<String, String>(32, 0.75f, true).apply {
        // Auto-evict oldest entries when cache grows beyond 50 items
    }
    private val cacheMaxSize = 50

    // ─── Public API ──────────────────────────────────────────────────────────────

    /**
     * Send a chat message. Includes:
     *  - duplicate-request guard
     *  - RPM cooldown (min 2 s between requests)
     *  - response cache (same question → instant reply)
     *  - retry once on transient errors (rate-limit / timeout)
     */
    suspend fun sendChatMessage(
        history: List<Content>,
        userMessage: String
    ): Result<String> {
        // Guard: block if a request is already running
        if (isRequestInFlight) {
            return Result.failure(Exception("⏳ Please wait for the current response to finish."))
        }

        // Cache hit — return instantly without an API call
        val cacheKey = userMessage.trim().lowercase()
        responseCache[cacheKey]?.let { cached ->
            return Result.success(cached)
        }

        // Cooldown — enforce 2 s minimum between requests (free tier = 15 RPM)
        val now = System.currentTimeMillis()
        val elapsed = now - lastRequestTime
        if (elapsed < COOLDOWN_MS) {
            delay(COOLDOWN_MS - elapsed)
        }

        isRequestInFlight = true
        lastRequestTime = System.currentTimeMillis()

        return try {
            val response = sendWithRetry(history, userMessage)
            // Store in cache
            if (responseCache.size >= cacheMaxSize) {
                responseCache.remove(responseCache.keys.first())
            }
            responseCache[cacheKey] = response
            Result.success(response)
        } catch (e: Exception) {
            Result.failure(Exception(parseError(e)))
        } finally {
            isRequestInFlight = false
        }
    }

    /**
     * Product lookup — single-shot with cache & cooldown.
     */
    suspend fun lookupProduct(query: String): Result<String> {
        if (isRequestInFlight) {
            return Result.failure(Exception("⏳ Please wait for the current response to finish."))
        }

        val cacheKey = "product:${query.trim().lowercase()}"
        responseCache[cacheKey]?.let { return Result.success(it) }

        val now = System.currentTimeMillis()
        val elapsed = now - lastRequestTime
        if (elapsed < COOLDOWN_MS) delay(COOLDOWN_MS - elapsed)

        isRequestInFlight = true
        lastRequestTime = System.currentTimeMillis()

        return try {
            val userContent = content("user") { text(query) }
            val result = productModel.generateContent(userContent)
            val text = result.text?.trim()
                ?: return Result.failure(Exception("Empty product response. Please try again."))
            responseCache[cacheKey] = text
            Result.success(text)
        } catch (e: Exception) {
            Result.failure(Exception(parseError(e)))
        } finally {
            isRequestInFlight = false
        }
    }

    val isBusy: Boolean get() = isRequestInFlight

    // ─── Private helpers ─────────────────────────────────────────────────────────

    /**
     * Sends the message, retries once after a delay on quota / timeout errors.
     */
    private suspend fun sendWithRetry(
        history: List<Content>,
        userMessage: String,
        attempt: Int = 1
    ): String {
        return try {
            val chat = chatModel.startChat(history)
            val userContent = content("user") { text(userMessage) }
            val result = chat.sendMessage(userContent)
            result.text?.trim()
                ?: throw Exception("Empty response from AI. Please try again.")
        } catch (e: Exception) {
            val isRetryable = isRetryableError(e)
            if (attempt < MAX_RETRIES && isRetryable) {
                delay(RETRY_DELAY_MS)
                sendWithRetry(history, userMessage, attempt + 1)
            } else {
                throw e
            }
        }
    }

    private fun isRetryableError(e: Exception): Boolean {
        val msg = e.message ?: return false
        return msg.contains("quota", true) ||
                msg.contains("RESOURCE_EXHAUSTED", true) ||
                msg.contains("timeout", true) ||
                msg.contains("503", true) ||
                msg.contains("500", true)
    }

    private fun parseError(t: Throwable): String {
        val msg = t.localizedMessage ?: t.message ?: "Unknown error"
        return when {
            msg.contains("API key", true) ||
            msg.contains("PERMISSION_DENIED", true) ||
            msg.contains("API_KEY_INVALID", true) ->
                "🔑 Invalid API key. Please check your Gemini API key in strings.xml."

            msg.contains("quota", true) ||
            msg.contains("RESOURCE_EXHAUSTED", true) ->
                "🚦 Free tier limit reached. Please wait a minute and try again.\n\nTip: Gemini free tier allows 15 requests/minute."

            msg.contains("not found", true) ||
            msg.contains("404", true) ->
                "🤖 AI model unavailable. Please update the app."

            msg.contains("timeout", true) ->
                "⏱ Request timed out. Please check your internet connection."

            msg.contains("SAFETY", true) ||
            msg.contains("blocked", true) ->
                "🛡 This message was filtered for safety. Please rephrase your question."

            t is java.net.UnknownHostException ||
            t is java.net.ConnectException ->
                "📡 No internet connection. Please check your network."

            else -> "❌ AI Error: $msg"
        }
    }

    // ─── Constants ───────────────────────────────────────────────────────────────

    companion object {
        const val MODEL_NAME = "gemini-2.0-flash"

        /** Minimum milliseconds between API requests (free tier: 15 RPM = 4 s safe) */
        private const val COOLDOWN_MS = 2_000L

        /** Max retry attempts on transient errors */
        private const val MAX_RETRIES = 2

        /** Delay before retrying after a quota/timeout error */
        private const val RETRY_DELAY_MS = 3_000L

        const val SHOPPING_ASSISTANT_PROMPT = """You are ScanNGo AI, a friendly smart shopping assistant.
Your capabilities:
• Help users find products and compare prices
• Recommend deals, discounts, and best offers
• Track orders and provide delivery updates
• Suggest products based on user preferences

Guidelines:
• Keep responses SHORT (1-3 sentences) to save tokens
• Format prices in Indian Rupees (₹)
• Use emojis sparingly
• If asked about non-shopping topics, politely redirect to shopping"""

        const val PRODUCT_AGENT_PROMPT = """You are a Product Recognition AI for ScanNGo.
Respond with ONLY this JSON (no extra text, no markdown, no code blocks):
{"name":"Full Product Name","brand":"Brand Name","category":"Category","estimated_price":"₹XX.00","description":"One line description"}"""
    }
}
