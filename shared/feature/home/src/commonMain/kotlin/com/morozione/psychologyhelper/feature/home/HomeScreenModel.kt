package com.morozione.psychologyhelper.feature.home

import cafe.adriel.voyager.core.model.ScreenModel
import cafe.adriel.voyager.core.model.screenModelScope
import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.entity.Mood
import com.morozione.psychologyhelper.domain.entity.MoodEntry
import com.morozione.psychologyhelper.domain.entity.User
import com.morozione.psychologyhelper.domain.repository.DailyPlanRepository
import com.morozione.psychologyhelper.domain.usecase.auth.GetCurrentUserUseCase
import com.morozione.psychologyhelper.domain.usecase.mood.AddMoodEntryUseCase
import com.morozione.psychologyhelper.domain.usecase.mood.GetMoodEntriesUseCase
import com.morozione.psychologyhelper.domain.usecase.plan.GetOrCreateDailyPlanUseCase
import com.morozione.psychologyhelper.domain.usecase.plan.SetPlanItemDoneUseCase
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.home_error_load_moods
import com.morozione.psychologyhelper.feature.home.resources.home_error_load_user
import com.morozione.psychologyhelper.feature.home.resources.home_error_log_mood
import com.morozione.psychologyhelper.feature.home.resources.home_error_plan
import com.morozione.psychologyhelper.feature.home.resources.home_error_plan_update
import kotlin.random.Random
import kotlin.time.Clock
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
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.datetime.DateTimeUnit
import kotlinx.datetime.Instant
import kotlinx.datetime.LocalDate
import kotlinx.datetime.TimeZone
import kotlinx.datetime.minus
import kotlinx.datetime.toLocalDateTime
import org.jetbrains.compose.resources.getString

data class HomeState(
    val user: User? = null,
    val recentMoodEntries: List<MoodEntry> = emptyList(),
    val streakDays: Int = 0,
    val hasTodayEntry: Boolean = false,
    val isLoading: Boolean = true,
    val error: String? = null,
    val selectedTab: BottomTab = BottomTab.HOME,
    val dailyPlan: DailyPlan? = null,
    val isPlanLoading: Boolean = false,
    val planError: String? = null
)

sealed class HomeIntent {
    object LoadData : HomeIntent()
    object Retry : HomeIntent()
    data class LogMood(val mood: Mood) : HomeIntent()
    data class SelectTab(val tab: BottomTab) : HomeIntent()
    data class TogglePlanItem(val itemId: String, val isDone: Boolean) : HomeIntent()
    object RetryPlan : HomeIntent()
}

sealed class HomeEffect {
    data class ShowError(val message: String) : HomeEffect()
}

class HomeScreenModel(
    private val getCurrentUserUseCase: GetCurrentUserUseCase,
    private val getMoodEntriesUseCase: GetMoodEntriesUseCase,
    private val addMoodEntryUseCase: AddMoodEntryUseCase,
    private val getOrCreateDailyPlan: GetOrCreateDailyPlanUseCase,
    private val setPlanItemDone: SetPlanItemDoneUseCase,
    private val dailyPlanRepository: DailyPlanRepository
) : ScreenModel {

    private var planJob: Job? = null

    private val _state = MutableStateFlow(HomeState())
    val state: StateFlow<HomeState> = _state.asStateFlow()

    private val _effects = MutableSharedFlow<HomeEffect>(extraBufferCapacity = 1)
    val effects: SharedFlow<HomeEffect> = _effects.asSharedFlow()

    init {
        onIntent(HomeIntent.LoadData)
    }

    fun onIntent(intent: HomeIntent) {
        when (intent) {
            is HomeIntent.LoadData -> loadData()
            is HomeIntent.Retry -> {
                reduce { copy(error = null, isLoading = true) }
                loadData()
            }
            is HomeIntent.LogMood -> logMood(intent.mood)
            is HomeIntent.SelectTab -> reduce { copy(selectedTab = intent.tab) }
            is HomeIntent.TogglePlanItem -> togglePlanItem(intent.itemId, intent.isDone)
            is HomeIntent.RetryPlan -> _state.value.user?.id?.let { loadPlan(it) }
        }
    }

    private fun loadPlan(userId: String) {
        planJob?.cancel()
        planJob = screenModelScope.launch {
            val now = Clock.System.now()
            val today = now.toLocalDateTime(TimeZone.currentSystemDefault()).date.toString()
            reduce { copy(isPlanLoading = true, planError = null) }
            getOrCreateDailyPlan(userId, today, now.toEpochMilliseconds()).onFailure { e ->
                val message = e.message ?: getString(Res.string.home_error_plan)
                reduce { copy(isPlanLoading = false, planError = message) }
                return@launch
            }
            dailyPlanRepository.observePlan(userId, today)
                .catch { e -> reduce { copy(isPlanLoading = false, planError = e.message) } }
                .collectLatest { plan -> reduce { copy(dailyPlan = plan, isPlanLoading = false) } }
        }
    }

    private fun togglePlanItem(itemId: String, isDone: Boolean) {
        val userId = _state.value.user?.id ?: return
        val plan = _state.value.dailyPlan ?: return
        // Optimistic update so the checkbox reacts instantly; the snapshot listener confirms it.
        reduce {
            copy(dailyPlan = plan.copy(items = plan.items.map { if (it.id == itemId) it.copy(isDone = isDone) else it }))
        }
        screenModelScope.launch {
            setPlanItemDone(userId, plan, itemId, isDone).onFailure { e ->
                reduce { copy(dailyPlan = plan) }
                _effects.emit(HomeEffect.ShowError(e.message ?: getString(Res.string.home_error_plan_update)))
            }
        }
    }

    private fun loadData() {
        screenModelScope.launch {
            getCurrentUserUseCase()
                .filterNotNull()
                .catch { e ->
                    val message = e.message ?: getString(Res.string.home_error_load_user)
                    reduce { copy(isLoading = false, error = message) }
                }
                .collectLatest { user ->
                    reduce { copy(user = user, isLoading = false, error = null) }
                    loadPlan(user.id)
                    getMoodEntriesUseCase(user.id)
                        .catch { e ->
                            val message = e.message ?: getString(Res.string.home_error_load_moods)
                            reduce { copy(isLoading = false, error = message) }
                        }
                        .collectLatest { entries ->
                            val tz = TimeZone.currentSystemDefault()
                            val today = Clock.System.now().toLocalDateTime(tz).date
                            val hasTodayEntry = entries.any { entry ->
                                Instant.fromEpochMilliseconds(entry.timestamp).toLocalDateTime(tz).date == today
                            }
                            val streak = calculateStreak(entries, today, tz)
                            reduce {
                                copy(
                                    recentMoodEntries = entries.take(3),
                                    streakDays = streak,
                                    hasTodayEntry = hasTodayEntry,
                                    error = null
                                )
                            }
                        }
                }
        }
    }

    private fun logMood(mood: Mood) {
        val userId = _state.value.user?.id ?: return
        screenModelScope.launch {
            val entry = MoodEntry(
                id = generateId(),
                userId = userId,
                mood = mood,
                note = "",
                timestamp = Clock.System.now().toEpochMilliseconds()
            )
            addMoodEntryUseCase(entry).onFailure { e ->
                _effects.emit(HomeEffect.ShowError(e.message ?: getString(Res.string.home_error_log_mood)))
            }
        }
    }

    private fun calculateStreak(entries: List<MoodEntry>, today: LocalDate, tz: TimeZone): Int {
        if (entries.isEmpty()) return 0
        val entryDates = entries.map {
            Instant.fromEpochMilliseconds(it.timestamp).toLocalDateTime(tz).date
        }.toSet()
        var streak = 0
        var checkDate = today
        while (entryDates.contains(checkDate)) {
            streak++
            checkDate = checkDate.minus(1, DateTimeUnit.DAY)
        }
        return streak
    }

    private fun generateId(): String = buildString {
        repeat(20) { append(Random.nextInt(16).toString(16)) }
    }

    private fun reduce(reducer: HomeState.() -> HomeState) {
        _state.update { it.reducer() }
    }
}
