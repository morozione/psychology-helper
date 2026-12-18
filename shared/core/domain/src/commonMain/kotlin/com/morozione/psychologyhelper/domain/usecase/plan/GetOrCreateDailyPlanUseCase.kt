package com.morozione.psychologyhelper.domain.usecase.plan

import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointType
import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.entity.DailyPlanItem
import com.morozione.psychologyhelper.domain.entity.DailyPlanItemDraft
import com.morozione.psychologyhelper.domain.entity.PlanAction
import com.morozione.psychologyhelper.domain.repository.AssistantRepository
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository
import com.morozione.psychologyhelper.domain.repository.DailyPlanRepository
import com.morozione.psychologyhelper.domain.util.AppLanguage

/**
 * Returns today's plan, generating it on the first request of the day. Generation uses the AI when
 * available and falls back to a rule-based plan, so the feature also works without Gemini (e.g. iOS).
 */
class GetOrCreateDailyPlanUseCase(
    private val dailyPlanRepository: DailyPlanRepository,
    private val checkpointRepository: CheckpointRepository,
    private val assistantRepository: AssistantRepository,
    private val chatRepository: ChatRepository
) {
    suspend operator fun invoke(userId: String, date: String, nowMillis: Long): Result<DailyPlan> = runCatching {
        dailyPlanRepository.getPlan(userId, date)?.let { return@runCatching it }

        val openCheckpoints = runCatching { checkpointRepository.getOpenCheckpoints(userId) }
            .getOrDefault(emptyList())
        val openIds = openCheckpoints.map { it.id }.toSet()

        val aiDrafts = assistantRepository.generateDailyPlan(buildContext(userId, openCheckpoints))
            .getOrNull()
            .orEmpty()
            .filter { it.text.isNotBlank() }
            .map { draft -> if (draft.checkpointId in openIds) draft else draft.copy(checkpointId = null) }

        val drafts = aiDrafts.ifEmpty { fallbackDrafts(openCheckpoints) }.take(MAX_ITEMS)
        val plan = DailyPlan(
            date = date,
            items = drafts.mapIndexed { index, draft ->
                DailyPlanItem(
                    id = "${date}_$index",
                    text = draft.text.trim(),
                    action = draft.action,
                    checkpointId = draft.checkpointId
                )
            },
            generatedAt = nowMillis
        )
        dailyPlanRepository.savePlan(userId, plan).getOrThrow()
        plan
    }

    private suspend fun buildContext(userId: String, openCheckpoints: List<Checkpoint>): String = buildString {
        appendLine(chatRepository.getMoodContext(userId))
        if (openCheckpoints.isNotEmpty()) {
            appendLine("Open checkpoints (id | type | title | details):")
            openCheckpoints.forEach { appendLine("${it.id} | ${it.type.name} | ${it.title} | ${it.details}") }
        } else {
            appendLine("The user has no open checkpoints yet.")
        }
        val previous = runCatching { dailyPlanRepository.getRecentPlans(userId, 1) }.getOrDefault(emptyList())
        previous.firstOrNull()?.items?.filterNot { it.isDone }?.takeIf { it.isNotEmpty() }?.let { items ->
            appendLine("Items left undone in the previous plan: ${items.joinToString("; ") { it.text }}")
        }
    }

    // Plan text is stored in Firestore once per day, so it's written in the app language at generation time.
    private fun fallbackDrafts(openCheckpoints: List<Checkpoint>): List<DailyPlanItemDraft> = buildList {
        val texts = FallbackTexts.forLanguage(AppLanguage.current())
        openCheckpoints.filter { it.type == CheckpointType.ACTION }.take(2).forEach {
            add(DailyPlanItemDraft(texts.tryPrefix + it.title, PlanAction.NONE, it.id))
        }
        openCheckpoints.firstOrNull { it.type == CheckpointType.TOPIC }?.let {
            add(DailyPlanItemDraft(texts.talkPrefix + it.title, PlanAction.CHAT, it.id))
        }
        add(DailyPlanItemDraft(texts.breathing, PlanAction.BREATHING, null))
        add(DailyPlanItemDraft(texts.mood, PlanAction.MOOD, null))
        add(DailyPlanItemDraft(texts.journal, PlanAction.JOURNAL, null))
    }

    private class FallbackTexts(
        val tryPrefix: String,
        val talkPrefix: String,
        val breathing: String,
        val mood: String,
        val journal: String
    ) {
        companion object {
            fun forLanguage(language: AppLanguage): FallbackTexts = when (language) {
                AppLanguage.UKRAINIAN -> FallbackTexts(
                    tryPrefix = "Спробувати: ",
                    talkPrefix = "Обговорити в чаті: ",
                    breathing = "Виконати дихальну вправу 4-7-8",
                    mood = "Записати, як ви почуваєтеся сьогодні",
                    journal = "Написати три рядки в щоденнику"
                )
                AppLanguage.ENGLISH -> FallbackTexts(
                    tryPrefix = "Try: ",
                    talkPrefix = "Talk it through in chat: ",
                    breathing = "Do a 4-7-8 breathing exercise",
                    mood = "Log how you feel today",
                    journal = "Write three lines in your journal"
                )
            }
        }
    }

    private companion object {
        const val MAX_ITEMS = 4
    }
}
