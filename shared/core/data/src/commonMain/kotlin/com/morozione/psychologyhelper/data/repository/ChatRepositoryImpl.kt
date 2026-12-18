package com.morozione.psychologyhelper.data.repository

import com.morozione.psychologyhelper.data.dto.ChatMessageDto
import com.morozione.psychologyhelper.data.dto.ChatSessionDto
import com.morozione.psychologyhelper.data.remote.GeminiService
import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.ChatSession
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.repository.MoodRepository
import com.morozione.psychologyhelper.domain.util.AppLanguage
import dev.gitlive.firebase.firestore.Direction
import dev.gitlive.firebase.firestore.DocumentReference
import dev.gitlive.firebase.firestore.FirebaseFirestore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.datetime.Instant
import kotlinx.datetime.TimeZone
import kotlinx.datetime.toLocalDateTime
import kotlin.random.Random
import kotlin.time.Clock

class ChatRepositoryImpl(
    private val firestore: FirebaseFirestore,
    private val geminiService: GeminiService,
    private val moodRepository: MoodRepository
) : ChatRepository {

    private fun chatCollection(userId: String) =
        firestore.collection("users").document(userId).collection("chat")

    private fun sessionCollection(userId: String) =
        firestore.collection("users").document(userId).collection("chatSessions")

    override fun observeSessionMessages(userId: String, sessionId: String): Flow<List<ChatMessage>> =
        chatCollection(userId)
            .where { "sessionId" equalTo sessionId }
            .snapshots()
            .map { snapshot ->
                snapshot.documents.mapNotNull { doc ->
                    runCatching { doc.data<ChatMessageDto>().toDomain() }.getOrNull()
                }.sortedBy { it.timestamp }
            }

    override suspend fun getSessionMessages(userId: String, sessionId: String): List<ChatMessage> =
        chatCollection(userId)
            .where { "sessionId" equalTo sessionId }
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<ChatMessageDto>().toDomain() }.getOrNull() }
            .sortedBy { it.timestamp }

    override suspend fun getActiveSession(userId: String): ChatSession? =
        sessionCollection(userId)
            .where { "active" equalTo true }
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<ChatSessionDto>().toDomain() }.getOrNull() }
            .maxByOrNull { it.lastActivityAt }

    override suspend fun getUnanalyzedFinishedSessions(userId: String): List<ChatSession> =
        sessionCollection(userId)
            .where { "isAnalyzed" equalTo false }
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<ChatSessionDto>().toDomain() }.getOrNull() }
            .filterNot { it.isActive }

    override suspend fun getRecentAnalyzedSessions(userId: String, limit: Int): List<ChatSession> =
        sessionCollection(userId)
            .orderBy("startedAt", Direction.DESCENDING)
            .limit(limit * 3)
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<ChatSessionDto>().toDomain() }.getOrNull() }
            .filter { it.isAnalyzed }
            .take(limit)

    override suspend fun startSession(
        userId: String,
        focusCheckpointId: String?,
        focusTitle: String?
    ): Result<ChatSession> = runCatching {
        val now = Clock.System.now().toEpochMilliseconds()
        val session = ChatSession(
            id = generateId(),
            startedAt = now,
            lastActivityAt = now,
            focusCheckpointId = focusCheckpointId,
            focusTitle = focusTitle
        )
        sessionCollection(userId).document(session.id).set(ChatSessionDto.fromDomain(session))
        session
    }

    override suspend fun saveSession(userId: String, session: ChatSession): Result<Unit> = runCatching {
        sessionCollection(userId).document(session.id).set(ChatSessionDto.fromDomain(session))
    }

    override suspend fun deleteSession(userId: String, sessionId: String): Result<Unit> = runCatching {
        val messageRefs = chatCollection(userId)
            .where { "sessionId" equalTo sessionId }
            .get()
            .documents
            .map { it.reference }
        deleteInBatches(messageRefs + sessionCollection(userId).document(sessionId))
    }

    override suspend fun sendMessage(
        userId: String,
        session: ChatSession,
        userMessage: String,
        history: List<ChatMessage>,
        assistantContext: String
    ): Result<ChatMessage> = runCatching {
        val userTimestamp = Clock.System.now().toEpochMilliseconds()
        val userChatMessage = ChatMessage(
            id = generateId(),
            content = userMessage,
            isFromUser = true,
            timestamp = userTimestamp,
            sessionId = session.id
        )
        chatCollection(userId).document(userChatMessage.id).set(ChatMessageDto.fromDomain(userChatMessage))
        saveSession(userId, session.copy(lastActivityAt = userTimestamp)).getOrThrow()

        val systemPrompt = """
            You are a compassionate psychological assistant.
            Background about the user (use it naturally, don't recite it):
            $assistantContext
            Be empathetic and reference their recent emotional state when relevant.
            Keep replies focused and practical; suggest one small next step when it fits.
            Always recommend professional help for serious concerns.
            Reply in the language the user writes in; the app is set to ${AppLanguage.current().englishName}.
        """.trimIndent()

        val aiText = geminiService.sendMessage(history + userChatMessage, systemPrompt).getOrThrow()

        val aiChatMessage = ChatMessage(
            id = generateId(),
            content = aiText,
            isFromUser = false,
            timestamp = Clock.System.now().toEpochMilliseconds(),
            sessionId = session.id
        )
        chatCollection(userId).document(aiChatMessage.id).set(ChatMessageDto.fromDomain(aiChatMessage))
        aiChatMessage
    }

    override suspend fun purgeExpiredMessages(userId: String, nowMillis: Long): Result<Int> = runCatching {
        val cutoff = nowMillis - ChatSession.MESSAGE_RETENTION_MS
        val expired = chatCollection(userId)
            .where { "timestamp" lessThan cutoff }
            .get()
            .documents
            .map { it.reference }
        deleteInBatches(expired)
        expired.size
    }

    override suspend fun getMoodContext(userId: String): String {
        val recentEntries = runCatching {
            moodRepository.getMoodEntries(userId).first().take(5)
        }.getOrElse { emptyList() }

        if (recentEntries.isEmpty()) return "No recent mood data available."

        val tz = TimeZone.currentSystemDefault()
        val formatted = recentEntries.joinToString(", ") { entry ->
            val dt = Instant.fromEpochMilliseconds(entry.timestamp).toLocalDateTime(tz)
            val month = dt.month.name.take(3).lowercase().replaceFirstChar { it.uppercase() }
            "${entry.mood.label} on $month ${dt.dayOfMonth}"
        }
        return "Recent moods: [$formatted]"
    }

    override suspend fun generateInsight(prompt: String): Result<String> =
        geminiService.generateInsight(prompt)

    private suspend fun deleteInBatches(refs: List<DocumentReference>) {
        refs.chunked(MAX_BATCH_WRITES).forEach { chunk ->
            val batch = firestore.batch()
            chunk.forEach { batch.delete(it) }
            batch.commit()
        }
    }

    private fun generateId(): String = buildString {
        repeat(20) { append(Random.nextInt(16).toString(16)) }
    }

    private companion object {
        const val MAX_BATCH_WRITES = 500
    }
}
