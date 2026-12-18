package com.morozione.psychologyhelper.feature.chat

import com.morozione.psychologyhelper.feature.chat.resources.Res
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_error_load
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_error_update
import org.jetbrains.compose.resources.getString
import cafe.adriel.voyager.core.model.ScreenModel
import cafe.adriel.voyager.core.model.screenModelScope
import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import com.morozione.psychologyhelper.domain.repository.CheckpointRepository
import com.morozione.psychologyhelper.domain.usecase.auth.GetCurrentUserUseCase
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class CheckpointsState(
    val open: List<Checkpoint> = emptyList(),
    val resolved: List<Checkpoint> = emptyList(),
    val isLoading: Boolean = true,
    val error: String? = null,
    val userId: String = ""
)

sealed class CheckpointsIntent {
    data class SetStatus(val checkpointId: String, val status: CheckpointStatus) : CheckpointsIntent()
    object Retry : CheckpointsIntent()
}

sealed class CheckpointsEffect {
    data class ShowError(val message: String) : CheckpointsEffect()
}

class CheckpointsScreenModel(
    private val getCurrentUserUseCase: GetCurrentUserUseCase,
    private val checkpointRepository: CheckpointRepository
) : ScreenModel {

    private val _state = MutableStateFlow(CheckpointsState())
    val state: StateFlow<CheckpointsState> = _state.asStateFlow()

    private val _effects = MutableSharedFlow<CheckpointsEffect>(extraBufferCapacity = 1)
    val effects: SharedFlow<CheckpointsEffect> = _effects.asSharedFlow()

    init {
        load()
    }

    fun onIntent(intent: CheckpointsIntent) {
        when (intent) {
            is CheckpointsIntent.SetStatus -> setStatus(intent.checkpointId, intent.status)
            is CheckpointsIntent.Retry -> load()
        }
    }

    private fun load() {
        screenModelScope.launch {
            reduce { copy(isLoading = true, error = null) }
            getCurrentUserUseCase().filterNotNull().collectLatest { user ->
                reduce { copy(userId = user.id) }
                checkpointRepository.observeCheckpoints(user.id)
                    .catch { e ->
                        val message = e.message ?: getString(Res.string.checkpoints_error_load)
                        reduce { copy(isLoading = false, error = message) }
                    }
                    .collectLatest { checkpoints ->
                        val (open, resolved) = checkpoints.partition { it.status == CheckpointStatus.OPEN }
                        reduce {
                            copy(
                                open = open,
                                resolved = resolved
                                    .sortedByDescending { it.resolvedAt ?: it.createdAt }
                                    .take(MAX_RESOLVED_SHOWN),
                                isLoading = false,
                                error = null
                            )
                        }
                    }
            }
        }
    }

    private fun setStatus(checkpointId: String, status: CheckpointStatus) {
        val userId = _state.value.userId
        if (userId.isBlank()) return
        screenModelScope.launch {
            checkpointRepository.updateStatus(userId, checkpointId, status).onFailure { e ->
                _effects.emit(CheckpointsEffect.ShowError(e.message ?: getString(Res.string.checkpoints_error_update)))
            }
        }
    }

    private fun reduce(reducer: CheckpointsState.() -> CheckpointsState) {
        _state.update { it.reducer() }
    }

    private companion object {
        const val MAX_RESOLVED_SHOWN = 20
    }
}
