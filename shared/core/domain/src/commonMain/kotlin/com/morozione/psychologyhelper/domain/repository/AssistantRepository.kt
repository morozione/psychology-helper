package com.morozione.psychologyhelper.domain.repository

import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.DailyPlanItemDraft
import com.morozione.psychologyhelper.domain.entity.SessionAnalysis

/** AI-backed operations that turn conversations into structured follow-up work. */
interface AssistantRepository {
    suspend fun analyzeSession(messages: List<ChatMessage>, focusTitle: String?): Result<SessionAnalysis>
    suspend fun generateDailyPlan(context: String): Result<List<DailyPlanItemDraft>>
}
