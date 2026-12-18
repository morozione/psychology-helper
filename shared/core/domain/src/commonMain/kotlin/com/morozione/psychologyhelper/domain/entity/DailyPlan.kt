package com.morozione.psychologyhelper.domain.entity

enum class PlanAction { NONE, BREATHING, JOURNAL, CHAT, MOOD }

data class DailyPlanItem(
    val id: String,
    val text: String,
    val action: PlanAction = PlanAction.NONE,
    val checkpointId: String? = null,
    val isDone: Boolean = false
)

data class DailyPlanItemDraft(
    val text: String,
    val action: PlanAction,
    val checkpointId: String?
)

/** [date] is an ISO local date (yyyy-MM-dd), which also makes plans sortable by document id. */
data class DailyPlan(
    val date: String,
    val items: List<DailyPlanItem>,
    val generatedAt: Long
) {
    val completedCount: Int get() = items.count { it.isDone }
}
