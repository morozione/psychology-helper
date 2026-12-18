package com.morozione.psychologyhelper.domain.usecase.chat

import com.morozione.psychologyhelper.domain.entity.ChatSession
import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.repository.AssistantRepository
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository

data class SessionOutcome(
    val session: ChatSession,
    val checkpoints: List<Checkpoint>
)

/**
 * Closes a session and turns it into a summary plus checkpoints.
 *
 * Returns `success(null)` when the session had no user messages (it's discarded instead).
 * If analysis fails the session stays closed but un-analysed, so [ResumeChatUseCase] retries it
 * later — messages live for [ChatSession.MESSAGE_RETENTION_MS], which bounds the retry window.
 */
class FinishChatSessionUseCase(
    private val chatRepository: ChatRepository,
    private val assistantRepository: AssistantRepository,
    private val checkpointRepository: CheckpointRepository
) {
    suspend operator fun invoke(userId: String, session: ChatSession, nowMillis: Long): Result<SessionOutcome?> =
        runCatching {
            val messages = chatRepository.getSessionMessages(userId, session.id)
            if (messages.none { it.isFromUser }) {
                chatRepository.deleteSession(userId, session.id).getOrThrow()
                return@runCatching null
            }

            val closed = session.copy(endedAt = session.endedAt ?: nowMillis)
            if (session.endedAt == null) {
                chatRepository.saveSession(userId, closed).getOrThrow()
            }

            val analysis = assistantRepository.analyzeSession(messages, closed.focusTitle).getOrThrow()

            // A crisis conversation must not be turned into a to-do list; the UI points to help instead.
            val checkpoints = if (analysis.riskFlag) {
                emptyList()
            } else {
                checkpointRepository.addCheckpoints(userId, closed.id, analysis.checkpoints).getOrThrow()
            }

            val analyzed = closed.copy(
                summary = analysis.summary,
                riskFlag = analysis.riskFlag,
                isAnalyzed = true
            )
            chatRepository.saveSession(userId, analyzed).getOrThrow()
            SessionOutcome(analyzed, checkpoints)
        }
}
