package com.morozione.psychologyhelper.data.dto

import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.ChatSession
import dev.gitlive.firebase.firestore.Timestamp
import dev.gitlive.firebase.firestore.TimestampSerializer
import dev.gitlive.firebase.firestore.fromMilliseconds
import kotlinx.serialization.Serializable

@Serializable
data class ChatMessageDto(
    val id: String = "",
    val content: String = "",
    val isFromUser: Boolean = true,
    val timestamp: Long = 0L,
    val sessionId: String = "",
    /**
     * Firestore TTL policies only act on Timestamp fields, so this can't be a Long like [timestamp].
     * Enable the policy in Firebase console → Firestore → TTL, collection group `chat`, field `expireAt`.
     */
    @Serializable(with = TimestampSerializer::class)
    val expireAt: Timestamp? = null
) {
    fun toDomain(): ChatMessage = ChatMessage(
        id = id,
        content = content,
        isFromUser = isFromUser,
        timestamp = timestamp,
        sessionId = sessionId
    )

    companion object {
        fun fromDomain(msg: ChatMessage): ChatMessageDto = ChatMessageDto(
            id = msg.id,
            content = msg.content,
            isFromUser = msg.isFromUser,
            timestamp = msg.timestamp,
            sessionId = msg.sessionId,
            expireAt = Timestamp.fromMilliseconds(
                (msg.timestamp + ChatSession.MESSAGE_RETENTION_MS).toDouble()
            )
        )
    }
}
