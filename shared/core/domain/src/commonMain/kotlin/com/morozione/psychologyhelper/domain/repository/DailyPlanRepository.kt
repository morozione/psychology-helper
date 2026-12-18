package com.morozione.psychologyhelper.domain.repository

import com.morozione.psychologyhelper.domain.entity.DailyPlan
import kotlinx.coroutines.flow.Flow

interface DailyPlanRepository {
    fun observePlan(userId: String, date: String): Flow<DailyPlan?>
    suspend fun getPlan(userId: String, date: String): DailyPlan?
    suspend fun getRecentPlans(userId: String, limit: Int): List<DailyPlan>
    suspend fun savePlan(userId: String, plan: DailyPlan): Result<Unit>
}
