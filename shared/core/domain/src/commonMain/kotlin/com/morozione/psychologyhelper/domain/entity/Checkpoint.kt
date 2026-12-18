package com.morozione.psychologyhelper.domain.entity

enum class CheckpointType(val label: String, val emoji: String) {
    TOPIC("Topic to revisit", "💬"),
    ACTION("Action to try", "🎯"),
    INSIGHT("Insight", "💡")
}

enum class CheckpointStatus { OPEN, DONE, DISMISSED }

data class Checkpoint(
    val id: String,
    val sessionId: String,
    val title: String,
    val details: String,
    val type: CheckpointType,
    val status: CheckpointStatus,
    val createdAt: Long,
    val resolvedAt: Long? = null
)

data class CheckpointDraft(
    val title: String,
    val details: String,
    val type: CheckpointType
)
