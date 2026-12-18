package com.morozione.psychologyhelper.data.repository

import com.morozione.psychologyhelper.data.dto.CheckpointDto
import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointDraft
import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository
import dev.gitlive.firebase.firestore.FirebaseFirestore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlin.time.Clock

class CheckpointRepositoryImpl(
    private val firestore: FirebaseFirestore
) : CheckpointRepository {

    private fun collection(userId: String) =
        firestore.collection("users").document(userId).collection("checkpoints")

    override fun observeCheckpoints(userId: String): Flow<List<Checkpoint>> =
        collection(userId).snapshots().map { snapshot ->
            snapshot.documents.mapNotNull { doc ->
                runCatching { doc.data<CheckpointDto>().toDomain() }.getOrNull()
            }.sortedByDescending { it.createdAt }
        }

    override suspend fun getOpenCheckpoints(userId: String): List<Checkpoint> =
        collection(userId)
            .where { "status" equalTo CheckpointStatus.OPEN.name }
            .get()
            .documents
            .mapNotNull { doc -> runCatching { doc.data<CheckpointDto>().toDomain() }.getOrNull() }
            .sortedByDescending { it.createdAt }

    override suspend fun addCheckpoints(
        userId: String,
        sessionId: String,
        drafts: List<CheckpointDraft>
    ): Result<List<Checkpoint>> = runCatching {
        val now = Clock.System.now().toEpochMilliseconds()
        // Ids derive from the session so a retried analysis overwrites instead of duplicating.
        val checkpoints = drafts.mapIndexed { index, draft ->
            Checkpoint(
                id = "${sessionId}_$index",
                sessionId = sessionId,
                title = draft.title,
                details = draft.details,
                type = draft.type,
                status = CheckpointStatus.OPEN,
                createdAt = now
            )
        }
        if (checkpoints.isNotEmpty()) {
            val batch = firestore.batch()
            checkpoints.forEach { batch.set(collection(userId).document(it.id), CheckpointDto.fromDomain(it)) }
            batch.commit()
        }
        checkpoints
    }

    override suspend fun updateStatus(
        userId: String,
        checkpointId: String,
        status: CheckpointStatus
    ): Result<Unit> = runCatching {
        val resolvedAt = if (status == CheckpointStatus.OPEN) null else Clock.System.now().toEpochMilliseconds()
        collection(userId).document(checkpointId).updateFields {
            "status" to status.name
            "resolvedAt" to resolvedAt
        }
    }
}
