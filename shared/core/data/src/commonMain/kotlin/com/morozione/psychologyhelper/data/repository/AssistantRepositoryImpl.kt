package com.morozione.psychologyhelper.data.repository

import com.morozione.psychologyhelper.data.remote.GeminiService
import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.CheckpointDraft
import com.morozione.psychologyhelper.domain.entity.CheckpointType
import com.morozione.psychologyhelper.domain.entity.DailyPlanItemDraft
import com.morozione.psychologyhelper.domain.entity.PlanAction
import com.morozione.psychologyhelper.domain.entity.SessionAnalysis
import com.morozione.psychologyhelper.domain.repository.AssistantRepository
import com.morozione.psychologyhelper.domain.util.AppLanguage
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
private data class AnalysisJson(
    val summary: String = "",
    val riskFlag: Boolean = false,
    val checkpoints: List<CheckpointJson> = emptyList()
)

@Serializable
private data class CheckpointJson(
    val title: String = "",
    val details: String = "",
    val type: String = CheckpointType.TOPIC.name
)

@Serializable
private data class PlanJson(val items: List<PlanItemJson> = emptyList())

@Serializable
private data class PlanItemJson(
    val text: String = "",
    val action: String = PlanAction.NONE.name,
    val checkpointId: String? = null
)

class AssistantRepositoryImpl(
    private val geminiService: GeminiService
) : AssistantRepository {

    private val json = Json { ignoreUnknownKeys = true; isLenient = true }

    override suspend fun analyzeSession(
        messages: List<ChatMessage>,
        focusTitle: String?
    ): Result<SessionAnalysis> = runCatching {
        val transcript = messages.takeLast(MAX_TRANSCRIPT_MESSAGES).joinToString("\n") { msg ->
            val speaker = if (msg.isFromUser) "User" else "Assistant"
            "$speaker: ${msg.content}"
        }
        val focusLine = focusTitle?.let { "The user started this conversation to work on: \"$it\".\n" }.orEmpty()
        val prompt = """
            You analyse a conversation between a user and a supportive wellbeing assistant.
            ${focusLine}Return ONLY a JSON object with this exact shape:
            {
              "summary": "2-3 sentences in second person (\"You talked about...\"), warm and neutral",
              "riskFlag": false,
              "checkpoints": [
                {"title": "short, max 8 words", "details": "one sentence", "type": "TOPIC | ACTION | INSIGHT"}
              ]
            }
            Rules:
            - riskFlag is true if the user mentions self-harm, suicidal thoughts, harming others, abuse,
              or an acute crisis. In that case return an empty checkpoints array.
            - 1 to $MAX_CHECKPOINTS checkpoints, only things that are genuinely useful to follow up on.
            - TOPIC = something worth discussing again; ACTION = a small concrete step the user could try;
              INSIGHT = a realisation worth remembering.
            - Write in the language the user used; if unclear, use ${AppLanguage.current().englishName}.

            Conversation:
            $transcript
        """.trimIndent()

        val parsed = json.decodeFromString<AnalysisJson>(stripCodeFence(geminiService.generateJson(prompt).getOrThrow()))
        SessionAnalysis(
            summary = parsed.summary.trim(),
            riskFlag = parsed.riskFlag,
            checkpoints = if (parsed.riskFlag) emptyList() else parsed.checkpoints
                .filter { it.title.isNotBlank() }
                .take(MAX_CHECKPOINTS)
                .map { cp ->
                    CheckpointDraft(
                        title = cp.title.trim(),
                        details = cp.details.trim(),
                        type = runCatching { CheckpointType.valueOf(cp.type.trim().uppercase()) }
                            .getOrDefault(CheckpointType.TOPIC)
                    )
                }
        )
    }

    override suspend fun generateDailyPlan(context: String): Result<List<DailyPlanItemDraft>> = runCatching {
        val prompt = """
            You create a short daily wellbeing plan for one user of a mental-wellness app.
            Return ONLY a JSON object with this exact shape:
            {
              "items": [
                {"text": "one concrete, gentle task for today, max 12 words", "action": "NONE | BREATHING | JOURNAL | CHAT | MOOD", "checkpointId": "id or null"}
              ]
            }
            Rules:
            - 2 to 4 items, achievable in under 15 minutes each.
            - Prefer items that move the user's open checkpoints forward; copy that checkpoint's id into checkpointId.
            - action links the item to an app feature: BREATHING = breathing exercise, JOURNAL = write in the journal,
              CHAT = talk it through with the assistant, MOOD = log today's mood, NONE = done outside the app.
            - If something was left undone yesterday, you may offer a smaller version of it, without blame.
            - Write every item in ${AppLanguage.current().englishName}.

            About the user:
            $context
        """.trimIndent()

        val parsed = json.decodeFromString<PlanJson>(stripCodeFence(geminiService.generateJson(prompt).getOrThrow()))
        parsed.items.filter { it.text.isNotBlank() }.map { item ->
            DailyPlanItemDraft(
                text = item.text.trim(),
                action = runCatching { PlanAction.valueOf(item.action.trim().uppercase()) }
                    .getOrDefault(PlanAction.NONE),
                checkpointId = item.checkpointId?.takeIf { it.isNotBlank() && it != "null" }
            )
        }
    }

    /** JSON mode usually returns bare JSON, but models occasionally still wrap it in a ``` fence. */
    private fun stripCodeFence(text: String): String =
        text.trim().removePrefix("```json").removePrefix("```").removeSuffix("```").trim()

    private companion object {
        const val MAX_CHECKPOINTS = 5
        const val MAX_TRANSCRIPT_MESSAGES = 60
    }
}
