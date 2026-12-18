package com.morozione.psychologyhelper.domain.usecase.chat

import com.morozione.psychologyhelper.domain.entity.ChatSession
import com.morozione.psychologyhelper.domain.repository.ChatRepository

/**
 * Housekeeping run whenever the chat opens: purges expired messages, retries analysis that failed
 * earlier, and auto-finishes a session that has been idle past the inactivity timeout.
 *
 * Returns the session the user can keep talking in, or null when a fresh one should be started.
 */
class ResumeChatUseCase(
    private val chatRepository: ChatRepository,
    private val finishChatSession: FinishChatSessionUseCase
) {
    suspend operator fun invoke(userId: String, nowMillis: Long): ChatSession? {
        // Best-effort cleanup steps: a failure here must not block the user from chatting.
        chatRepository.purgeExpiredMessages(userId, nowMillis)
        chatRepository.getUnanalyzedFinishedSessions(userId).forEach { session ->
            finishChatSession(userId, session, nowMillis)
        }

        val active = chatRepository.getActiveSession(userId) ?: return null
        if (active.isInactive(nowMillis)) {
            finishChatSession(userId, active, nowMillis)
            return null
        }
        return active
    }
}
