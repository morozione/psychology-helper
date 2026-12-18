package com.morozione.psychologyhelper.data.dto

import com.morozione.psychologyhelper.domain.entity.ChatSession
import kotlinx.serialization.Serializable

@Serializable
data class ChatSessionDto(
    val id: String = "",
    val startedAt: Long = 0L,
    val lastActivityAt: Long = 0L,
    val endedAt: Long? = null,
    /** Mirrors `endedAt == null`; stored separately because Firestore can't index a missing field. */
    val active: Boolean = true,
    val summary: String = "",
    val riskFlag: Boolean = false,
    val isAnalyzed: Boolean = false,
    val focusCheckpointId: String? = null,
    val focusTitle: String? = null
) {
    fun toDomain(): ChatSession = ChatSession(
        id = id,
        startedAt = startedAt,
        lastActivityAt = lastActivityAt,
        endedAt = endedAt,
        summary = summary,
        riskFlag = riskFlag,
        isAnalyzed = isAnalyzed,
        focusCheckpointId = focusCheckpointId,
        focusTitle = focusTitle
    )

    companion object {
        fun fromDomain(session: ChatSession): ChatSessionDto = ChatSessionDto(
            id = session.id,
            startedAt = session.startedAt,
            lastActivityAt = session.lastActivityAt,
            endedAt = session.endedAt,
            active = session.isActive,
            summary = session.summary,
            riskFlag = session.riskFlag,
            isAnalyzed = session.isAnalyzed,
            focusCheckpointId = session.focusCheckpointId,
            focusTitle = session.focusTitle
        )
    }
}
