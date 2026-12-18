package com.morozione.psychologyhelper.data.dto

import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import com.morozione.psychologyhelper.domain.entity.CheckpointType
import kotlinx.serialization.Serializable

@Serializable
data class CheckpointDto(
    val id: String = "",
    val sessionId: String = "",
    val title: String = "",
    val details: String = "",
    val type: String = CheckpointType.TOPIC.name,
    val status: String = CheckpointStatus.OPEN.name,
    val createdAt: Long = 0L,
    val resolvedAt: Long? = null
) {
    fun toDomain(): Checkpoint = Checkpoint(
        id = id,
        sessionId = sessionId,
        title = title,
        details = details,
        type = runCatching { CheckpointType.valueOf(type) }.getOrDefault(CheckpointType.TOPIC),
        status = runCatching { CheckpointStatus.valueOf(status) }.getOrDefault(CheckpointStatus.OPEN),
        createdAt = createdAt,
        resolvedAt = resolvedAt
    )

    companion object {
        fun fromDomain(checkpoint: Checkpoint): CheckpointDto = CheckpointDto(
            id = checkpoint.id,
            sessionId = checkpoint.sessionId,
            title = checkpoint.title,
            details = checkpoint.details,
            type = checkpoint.type.name,
            status = checkpoint.status.name,
            createdAt = checkpoint.createdAt,
            resolvedAt = checkpoint.resolvedAt
        )
    }
}
