package com.morozione.psychologyhelper.domain.repository

import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointDraft
import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import kotlinx.coroutines.flow.Flow

interface CheckpointRepository {
    fun observeCheckpoints(userId: String): Flow<List<Checkpoint>>
    suspend fun getOpenCheckpoints(userId: String): List<Checkpoint>
    suspend fun addCheckpoints(
        userId: String,
        sessionId: String,
        drafts: List<CheckpointDraft>
    ): Result<List<Checkpoint>>
    suspend fun updateStatus(userId: String, checkpointId: String, status: CheckpointStatus): Result<Unit>
}
