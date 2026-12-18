package com.morozione.psychologyhelper.feature.chat

import com.morozione.psychologyhelper.feature.chat.resources.Res
import com.morozione.psychologyhelper.feature.chat.resources.chat_error_delete
import com.morozione.psychologyhelper.feature.chat.resources.chat_error_load_messages
import com.morozione.psychologyhelper.feature.chat.resources.chat_error_open
import com.morozione.psychologyhelper.feature.chat.resources.chat_error_send
import com.morozione.psychologyhelper.feature.chat.resources.chat_error_start
import com.morozione.psychologyhelper.feature.chat.resources.chat_saved_analyse_later
import org.jetbrains.compose.resources.getString
import cafe.adriel.voyager.core.model.ScreenModel
import cafe.adriel.voyager.core.model.screenModelScope
import com.morozione.psychologyhelper.domain.entity.ChatMessage
import com.morozione.psychologyhelper.domain.entity.ChatSession
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.usecase.auth.GetCurrentUserUseCase
import com.morozione.psychologyhelper.domain.usecase.chat.BuildAssistantContextUseCase
import com.morozione.psychologyhelper.domain.usecase.chat.FinishChatSessionUseCase
import com.morozione.psychologyhelper.domain.usecase.chat.ResumeChatUseCase
import com.morozione.psychologyhelper.domain.usecase.chat.SessionOutcome
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlin.time.Clock

/** A checkpoint the user chose to work on; the next session starts around it. */
data class ChatFocus(val checkpointId: String, val title: String)

data class ChatState(
    val messages: List<ChatMessage> = emptyList(),
    val inputText: String = "",
    val isLoading: Boolean = true,
    val isSending: Boolean = false,
    val isFinishing: Boolean = false,
    val error: String? = null,
    val userId: String = "",
    val session: ChatSession? = null,
    val focus: ChatFocus? = null,
    val outcome: SessionOutcome? = null
) {
    val canFinish: Boolean get() = session != null && messages.any { it.isFromUser } && !isSending && !isFinishing
}

sealed class ChatIntent {
    data class UpdateInput(val text: String) : ChatIntent()
    object SendMessage : ChatIntent()
    object FinishSession : ChatIntent()
    object DiscardSession : ChatIntent()
    object StartNewSession : ChatIntent()
    object Retry : ChatIntent()
}

sealed class ChatEffect {
    object ScrollToBottom : ChatEffect()
    data class ShowMessage(val message: String) : ChatEffect()
}

class ChatScreenModel(
    private val chatRepository: ChatRepository,
    private val getCurrentUserUseCase: GetCurrentUserUseCase,
    private val resumeChat: ResumeChatUseCase,
    private val finishChatSession: FinishChatSessionUseCase,
    private val buildAssistantContext: BuildAssistantContextUseCase,
    initialFocus: ChatFocus?
) : ScreenModel {

    private val _state = MutableStateFlow(ChatState(focus = initialFocus))
    val state: StateFlow<ChatState> = _state.asStateFlow()

    private val _effects = MutableSharedFlow<ChatEffect>(extraBufferCapacity = 1)
    val effects: SharedFlow<ChatEffect> = _effects.asSharedFlow()

    private var messagesJob: Job? = null

    init {
        prepare()
    }

    fun onIntent(intent: ChatIntent) {
        when (intent) {
            is ChatIntent.UpdateInput -> reduce { copy(inputText = intent.text) }
            is ChatIntent.SendMessage -> sendMessage()
            is ChatIntent.FinishSession -> finishSession()
            is ChatIntent.DiscardSession -> discardSession()
            is ChatIntent.StartNewSession -> reduce { copy(outcome = null) }
            is ChatIntent.Retry -> prepare()
        }
    }

    private fun prepare() {
        screenModelScope.launch {
            reduce { copy(isLoading = true, error = null) }
            runCatching {
                val user = getCurrentUserUseCase().filterNotNull().first()
                reduce { copy(userId = user.id) }
                val now = Clock.System.now().toEpochMilliseconds()
                var active = resumeChat(user.id, now)

                // Opening the chat for a specific checkpoint closes whatever unrelated session was running.
                val focus = _state.value.focus
                if (focus != null && active != null && active.focusCheckpointId != focus.checkpointId) {
                    finishChatSession(user.id, active, now)
                    active = null
                }
                active
            }.fold(
                onSuccess = { active ->
                    reduce { copy(isLoading = false) }
                    attachSession(active)
                },
                onFailure = { e ->
                    val message = e.message ?: getString(Res.string.chat_error_open)
                    reduce { copy(isLoading = false, error = message) }
                }
            )
        }
    }

    private fun attachSession(session: ChatSession?) {
        messagesJob?.cancel()
        reduce { copy(session = session, messages = emptyList()) }
        if (session == null) return
        messagesJob = screenModelScope.launch {
            chatRepository.observeSessionMessages(_state.value.userId, session.id)
                .catch { e ->
                    val message = e.message ?: getString(Res.string.chat_error_load_messages)
                    reduce { copy(error = message) }
                }
                .collectLatest { messages -> reduce { copy(messages = messages) } }
        }
    }

    private fun sendMessage() {
        val text = _state.value.inputText.trim()
        val userId = _state.value.userId
        if (text.isBlank() || userId.isBlank() || _state.value.isSending) return

        screenModelScope.launch {
            reduce { copy(inputText = "", isSending = true, error = null, outcome = null) }

            val session = _state.value.session ?: run {
                val focus = _state.value.focus
                chatRepository.startSession(userId, focus?.checkpointId, focus?.title)
                    .onSuccess { attachSession(it) }
                    .getOrElse { e ->
                        failSend(e.message ?: getString(Res.string.chat_error_start), text)
                        return@launch
                    }
            }

            val context = buildAssistantContext(userId, session)
            chatRepository.sendMessage(
                userId = userId,
                session = session,
                userMessage = text,
                history = _state.value.messages.filter { it.sessionId == session.id },
                assistantContext = context
            ).fold(
                onSuccess = {
                    val now = Clock.System.now().toEpochMilliseconds()
                    reduce { copy(isSending = false, session = session.copy(lastActivityAt = now)) }
                    _effects.emit(ChatEffect.ScrollToBottom)
                },
                onFailure = { e -> failSend(e.message ?: getString(Res.string.chat_error_send), null) }
            )
        }
    }

    private suspend fun failSend(message: String, restoreInput: String?) {
        reduce { copy(isSending = false, error = message, inputText = restoreInput ?: inputText) }
        _effects.emit(ChatEffect.ShowMessage(message))
    }

    private fun finishSession() {
        val current = _state.value
        val session = current.session ?: return
        if (!current.canFinish) return

        screenModelScope.launch {
            reduce { copy(isFinishing = true) }
            val result = finishChatSession(current.userId, session, Clock.System.now().toEpochMilliseconds())
            attachSession(null)
            reduce { copy(isFinishing = false, focus = null) }
            result.fold(
                onSuccess = { outcome -> reduce { copy(outcome = outcome) } },
                onFailure = {
                    _effects.emit(
                        ChatEffect.ShowMessage(getString(Res.string.chat_saved_analyse_later))
                    )
                }
            )
        }
    }

    private fun discardSession() {
        val current = _state.value
        val session = current.session ?: return
        screenModelScope.launch {
            chatRepository.deleteSession(current.userId, session.id)
                .onSuccess {
                    attachSession(null)
                    reduce { copy(focus = null) }
                }
                .onFailure { e -> _effects.emit(ChatEffect.ShowMessage(e.message ?: getString(Res.string.chat_error_delete))) }
        }
    }

    private fun reduce(reducer: ChatState.() -> ChatState) {
        _state.update { it.reducer() }
    }
}
