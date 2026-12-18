package com.morozione.psychologyhelper.domain.usecase.chat

import com.morozione.psychologyhelper.domain.entity.ChatSession
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository
import com.morozione.psychologyhelper.domain.repository.DailyPlanRepository

/**
 * Builds the background the assistant gets instead of the full raw chat history: recent mood,
 * summaries of past sessions, open checkpoints and unfinished daily-plan items.
 */
class BuildAssistantContextUseCase(
    private val chatRepository: ChatRepository,
    private val checkpointRepository: CheckpointRepository,
    private val dailyPlanRepository: DailyPlanRepository
) {
    suspend operator fun invoke(userId: String, session: ChatSession): String {
        val mood = chatRepository.getMoodContext(userId)
        val summaries = runCatching {
            chatRepository.getRecentAnalyzedSessions(userId, RECENT_SESSIONS)
        }.getOrDefault(emptyList()).filter { it.summary.isNotBlank() }
        val openCheckpoints = runCatching {
            checkpointRepository.getOpenCheckpoints(userId)
        }.getOrDefault(emptyList()).take(MAX_CHECKPOINTS)
        val unfinishedItems = runCatching {
            dailyPlanRepository.getRecentPlans(userId, RECENT_PLANS)
        }.getOrDefault(emptyList()).flatMap { plan -> plan.items.filterNot { it.isDone }.map { it.text } }

        return buildString {
            appendLine(mood)
            if (summaries.isNotEmpty()) {
                appendLine("Summaries of previous conversations (newest first):")
                summaries.forEach { appendLine("- ${it.summary}") }
            }
            if (openCheckpoints.isNotEmpty()) {
                appendLine("Open checkpoints the user is working on:")
                openCheckpoints.forEach { appendLine("- [${it.type.label}] ${it.title}") }
            }
            if (unfinishedItems.isNotEmpty()) {
                appendLine("Daily-plan items the user has not completed yet (ask gently, without pressure):")
                unfinishedItems.forEach { appendLine("- $it") }
            }
            session.focusTitle?.let {
                appendLine("The user opened this conversation specifically to work on: \"$it\". Start from that.")
            }
        }.trim()
    }

    private companion object {
        const val RECENT_SESSIONS = 3
        const val MAX_CHECKPOINTS = 5
        const val RECENT_PLANS = 2
    }
}
