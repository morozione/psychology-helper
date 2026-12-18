package com.morozione.psychologyhelper.data.dto

import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.entity.DailyPlanItem
import com.morozione.psychologyhelper.domain.entity.PlanAction
import kotlinx.serialization.Serializable

@Serializable
data class DailyPlanItemDto(
    val id: String = "",
    val text: String = "",
    val action: String = PlanAction.NONE.name,
    val checkpointId: String? = null,
    val isDone: Boolean = false
) {
    fun toDomain(): DailyPlanItem = DailyPlanItem(
        id = id,
        text = text,
        action = runCatching { PlanAction.valueOf(action) }.getOrDefault(PlanAction.NONE),
        checkpointId = checkpointId,
        isDone = isDone
    )

    companion object {
        fun fromDomain(item: DailyPlanItem): DailyPlanItemDto = DailyPlanItemDto(
            id = item.id,
            text = item.text,
            action = item.action.name,
            checkpointId = item.checkpointId,
            isDone = item.isDone
        )
    }
}

@Serializable
data class DailyPlanDto(
    val date: String = "",
    val items: List<DailyPlanItemDto> = emptyList(),
    val generatedAt: Long = 0L
) {
    fun toDomain(): DailyPlan = DailyPlan(
        date = date,
        items = items.map { it.toDomain() },
        generatedAt = generatedAt
    )

    companion object {
        fun fromDomain(plan: DailyPlan): DailyPlanDto = DailyPlanDto(
            date = plan.date,
            items = plan.items.map { DailyPlanItemDto.fromDomain(it) },
            generatedAt = plan.generatedAt
        )
    }
}
