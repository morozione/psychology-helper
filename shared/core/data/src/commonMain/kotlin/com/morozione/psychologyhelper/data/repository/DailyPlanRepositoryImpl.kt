package com.morozione.psychologyhelper.data.repository

import com.morozione.psychologyhelper.data.dto.DailyPlanDto
import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.repository.DailyPlanRepository
import dev.gitlive.firebase.firestore.Direction
import dev.gitlive.firebase.firestore.FirebaseFirestore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

class DailyPlanRepositoryImpl(
    private val firestore: FirebaseFirestore
) : DailyPlanRepository {

    /** One document per day, keyed by the ISO date. */
    private fun collection(userId: String) =
        firestore.collection("users").document(userId).collection("dailyPlans")

    override fun observePlan(userId: String, date: String): Flow<DailyPlan?> =
        collection(userId).document(date).snapshots.map { snapshot ->
            if (!snapshot.exists) null
            else runCatching { snapshot.data<DailyPlanDto>().toDomain() }.getOrNull()
        }

    override suspend fun getPlan(userId: String, date: String): DailyPlan? {
        val snapshot = collection(userId).document(date).get()
        if (!snapshot.exists) return null
        return runCatching { snapshot.data<DailyPlanDto>().toDomain() }.getOrNull()
    }

    override suspend fun getRecentPlans(userId: String, limit: Int): List<DailyPlan> =
        collection(userId)
            .orderBy("date", Direction.DESCENDING)
            .limit(limit)
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<DailyPlanDto>().toDomain() }.getOrNull() }

    override suspend fun savePlan(userId: String, plan: DailyPlan): Result<Unit> = runCatching {
        collection(userId).document(plan.date).set(DailyPlanDto.fromDomain(plan))
    }
}
