package com.morozione.psychologyhelper.domain.usecase.plan

import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.entity.PlanAction
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository
import com.morozione.psychologyhelper.domain.repository.DailyPlanRepository

class SetPlanItemDoneUseCase(
    private val dailyPlanRepository: DailyPlanRepository,
    private val checkpointRepository: CheckpointRepository
) {
    suspend operator fun invoke(userId: String, plan: DailyPlan, itemId: String, isDone: Boolean): Result<DailyPlan> =
        runCatching {
            val item = plan.items.firstOrNull { it.id == itemId } ?: error("Plan item $itemId not found")
            val updated = plan.copy(items = plan.items.map { if (it.id == itemId) it.copy(isDone = isDone) else it })
            dailyPlanRepository.savePlan(userId, updated).getOrThrow()

            // Doing a concrete step completes its checkpoint; merely talking about a topic doesn't.
            val checkpointId = item.checkpointId
            if (checkpointId != null && item.action != PlanAction.CHAT) {
                val status = if (isDone) CheckpointStatus.DONE else CheckpointStatus.OPEN
                checkpointRepository.updateStatus(userId, checkpointId, status).getOrThrow()
            }
            updated
        }
}
