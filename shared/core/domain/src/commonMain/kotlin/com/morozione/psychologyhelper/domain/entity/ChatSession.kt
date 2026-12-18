package com.morozione.psychologyhelper.domain.entity

data class ChatSession(
    val id: String,
    val startedAt: Long,
    val lastActivityAt: Long,
    val endedAt: Long? = null,
    val summary: String = "",
    val riskFlag: Boolean = false,
    val isAnalyzed: Boolean = false,
    val focusCheckpointId: String? = null,
    val focusTitle: String? = null
) {
    val isActive: Boolean get() = endedAt == null

    fun isInactive(nowMillis: Long): Boolean =
        isActive && nowMillis - lastActivityAt > SESSION_INACTIVITY_TIMEOUT_MS

    companion object {
        const val SESSION_INACTIVITY_TIMEOUT_MS: Long = 30L * 60L * 1000L
        const val MESSAGE_RETENTION_MS: Long = 7L * 24L * 60L * 60L * 1000L
    }
}
