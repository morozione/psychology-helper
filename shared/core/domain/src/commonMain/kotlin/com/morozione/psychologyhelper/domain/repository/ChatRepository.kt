package com.morozione.psychologyhelper.domain.repository

import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.ChatSession
import kotlinx.coroutines.flow.Flow

interface ChatRepository {
    fun observeSessionMessages(userId: String, sessionId: String): Flow<List<ChatMessage>>
    suspend fun getSessionMessages(userId: String, sessionId: String): List<ChatMessage>

    suspend fun getActiveSession(userId: String): ChatSession?
    suspend fun getUnanalyzedFinishedSessions(userId: String): List<ChatSession>
    suspend fun getRecentAnalyzedSessions(userId: String, limit: Int): List<ChatSession>
    suspend fun startSession(
        userId: String,
        focusCheckpointId: String? = null,
        focusTitle: String? = null
    ): Result<ChatSession>
    suspend fun saveSession(userId: String, session: ChatSession): Result<Unit>

    /** Deletes the session together with its messages, without analysing it. */
    suspend fun deleteSession(userId: String, sessionId: String): Result<Unit>

    suspend fun sendMessage(
        userId: String,
        session: ChatSession,
        userMessage: String,
        history: List<ChatMessage>,
        assistantContext: String
    ): Result<ChatMessage>

    /**
     * Client-side counterpart of the Firestore TTL policy on `expireAt`: removes messages older than
     * the retention window, including legacy messages written before `expireAt` existed.
     */
    suspend fun purgeExpiredMessages(userId: String, nowMillis: Long): Result<Int>

    suspend fun getMoodContext(userId: String): String
    suspend fun generateInsight(prompt: String): Result<String>
}
