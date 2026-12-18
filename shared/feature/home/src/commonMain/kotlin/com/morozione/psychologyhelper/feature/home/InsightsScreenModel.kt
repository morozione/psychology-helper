package com.morozione.psychologyhelper.feature.home

import cafe.adriel.voyager.core.model.ScreenModel
import cafe.adriel.voyager.core.model.screenModelScope
import com.morozione.psychologyhelper.domain.entity.Mood
import com.morozione.psychologyhelper.domain.entity.MoodEntry
import com.morozione.psychologyhelper.domain.repository.ChatRepository
import com.morozione.psychologyhelper.domain.usecase.mood.GetMoodEntriesUseCase
import com.morozione.psychologyhelper.domain.util.AppLanguage
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.insights_fallback
import com.morozione.psychologyhelper.ui.util.labelRes
import kotlin.time.Clock
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.datetime.DateTimeUnit
import kotlinx.datetime.Instant
import kotlinx.datetime.TimeZone
import kotlinx.datetime.minus
import kotlinx.datetime.toLocalDateTime
import org.jetbrains.compose.resources.getPluralString
import org.jetbrains.compose.resources.getString

data class InsightsState(
    val weekEntries: List<MoodEntry> = emptyList(),
    val weeklyInsight: String = "",
    val isLoadingInsight: Boolean = false,
    val totalEntries: Int = 0,
    val bestMood: Mood? = null,
    val isLoading: Boolean = true
)

sealed class InsightsIntent {
    data class Load(val userId: String) : InsightsIntent()
}

class InsightsScreenModel(
    private val getMoodEntriesUseCase: GetMoodEntriesUseCase,
    private val chatRepository: ChatRepository
) : ScreenModel {

    private val _state = MutableStateFlow(InsightsState())
    val state: StateFlow<InsightsState> = _state.asStateFlow()

    fun onIntent(intent: InsightsIntent) {
        when (intent) {
            is InsightsIntent.Load -> load(intent.userId)
        }
    }

    private fun load(userId: String) {
        screenModelScope.launch {
            getMoodEntriesUseCase(userId)
                .catch { reduce { copy(isLoading = false) } }
                .collectLatest { entries ->
                    val tz = TimeZone.currentSystemDefault()
                    val now = Clock.System.now()
                    val sevenDaysAgo = now.minus(7, DateTimeUnit.DAY, tz)

                    val weekEntries = entries.filter { entry ->
                        Instant.fromEpochMilliseconds(entry.timestamp) >= sevenDaysAgo
                    }

                    val bestMood = entries.minByOrNull { it.mood.ordinal }
                    reduce {
                        copy(
                            weekEntries = weekEntries,
                            totalEntries = entries.size,
                            bestMood = bestMood?.mood,
                            isLoading = false
                        )
                    }

                    if (weekEntries.isNotEmpty()) {
                        reduce { copy(isLoadingInsight = true) }
                        val moodList = weekEntries.joinToString(", ") { entry ->
                            val dt = Instant.fromEpochMilliseconds(entry.timestamp).toLocalDateTime(tz)
                            val month = dt.month.name.take(3).lowercase().replaceFirstChar { it.uppercase() }
                            "${entry.mood.label} on $month ${dt.dayOfMonth}"
                        }
                        val prompt = "The user's mood entries this week: $moodList. Give a 2-sentence empathetic insight about their emotional patterns. Write it in ${AppLanguage.current().englishName}."
                        chatRepository.generateInsight(prompt).fold(
                            onSuccess = { insight -> reduce { copy(weeklyInsight = insight, isLoadingInsight = false) } },
                            onFailure = {
                                // weekEntries is non-empty here, so there is always a mood to highlight.
                                val highlightMood = (bestMood ?: weekEntries.first()).mood
                                val fallback = getPluralString(
                                    Res.plurals.insights_fallback,
                                    weekEntries.size,
                                    weekEntries.size,
                                    getString(highlightMood.labelRes)
                                )
                                reduce { copy(weeklyInsight = fallback, isLoadingInsight = false) }
                            }
                        )
                    }
                }
        }
    }

    private fun reduce(reducer: InsightsState.() -> InsightsState) {
        _state.update { it.reducer() }
    }
}
