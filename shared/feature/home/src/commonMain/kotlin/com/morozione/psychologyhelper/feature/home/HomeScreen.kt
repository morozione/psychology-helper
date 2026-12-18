package com.morozione.psychologyhelper.feature.home

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import cafe.adriel.voyager.core.screen.Screen
import cafe.adriel.voyager.koin.koinScreenModel
import cafe.adriel.voyager.navigator.LocalNavigator
import cafe.adriel.voyager.navigator.currentOrThrow
import com.morozione.psychologyhelper.domain.entity.MoodEntry
import com.morozione.psychologyhelper.domain.entity.PlanAction
import com.morozione.psychologyhelper.feature.chat.ChatScreen
import com.morozione.psychologyhelper.feature.chat.CheckpointsScreen
import com.morozione.psychologyhelper.feature.chat.openChatFor
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.home_action_chat
import com.morozione.psychologyhelper.feature.home.resources.home_action_checkpoints
import com.morozione.psychologyhelper.feature.home.resources.home_action_journal
import com.morozione.psychologyhelper.feature.home.resources.home_empty_moods_description
import com.morozione.psychologyhelper.feature.home.resources.home_empty_moods_title
import com.morozione.psychologyhelper.feature.home.resources.home_greeting_afternoon
import com.morozione.psychologyhelper.feature.home.resources.home_greeting_evening
import com.morozione.psychologyhelper.feature.home.resources.home_greeting_morning
import com.morozione.psychologyhelper.feature.home.resources.home_greeting_with_name
import com.morozione.psychologyhelper.feature.home.resources.home_quick_actions
import com.morozione.psychologyhelper.feature.home.resources.home_recent_moods
import com.morozione.psychologyhelper.feature.home.resources.home_todays_mood
import com.morozione.psychologyhelper.feature.home.resources.tab_home
import com.morozione.psychologyhelper.feature.home.resources.tab_insights
import com.morozione.psychologyhelper.feature.home.resources.tab_journal
import com.morozione.psychologyhelper.feature.home.resources.tab_profile
import com.morozione.psychologyhelper.feature.home.resources.tab_tools
import com.morozione.psychologyhelper.feature.journal.JournalScreenContent
import com.morozione.psychologyhelper.feature.profile.ProfileScreenContent
import com.morozione.psychologyhelper.ui.component.DailyCheckInCard
import com.morozione.psychologyhelper.ui.component.EmptyState
import com.morozione.psychologyhelper.ui.component.LoadingContent
import com.morozione.psychologyhelper.ui.component.PsychologyCard
import com.morozione.psychologyhelper.ui.component.SectionTitle
import com.morozione.psychologyhelper.ui.component.StreakWidget
import com.morozione.psychologyhelper.ui.theme.Dimens
import com.morozione.psychologyhelper.ui.theme.GradientEnd
import com.morozione.psychologyhelper.ui.theme.GradientStart
import com.morozione.psychologyhelper.ui.util.localizedLabel
import kotlin.time.Clock
import kotlinx.datetime.Instant
import kotlinx.datetime.TimeZone
import kotlinx.datetime.toLocalDateTime
import org.jetbrains.compose.resources.StringResource
import org.jetbrains.compose.resources.stringResource

enum class BottomTab(val labelRes: StringResource, val emoji: String) {
    HOME(Res.string.tab_home, "🏠"),
    INSIGHTS(Res.string.tab_insights, "📊"),
    TOOLS(Res.string.tab_tools, "🫁"),
    JOURNAL(Res.string.tab_journal, "📔"),
    PROFILE(Res.string.tab_profile, "👤")
}

class HomeScreen : Screen {

    @Composable
    override fun Content() {
        val navigator = LocalNavigator.currentOrThrow
        val screenModel = koinScreenModel<HomeScreenModel>()
        val state by screenModel.state.collectAsState()
        val selectedTab = state.selectedTab

        LaunchedEffect(Unit) {
            screenModel.effects.collect { effect ->
                when (effect) {
                    is HomeEffect.ShowError -> {}
                }
            }
        }

        Scaffold(
            bottomBar = {
                NavigationBar {
                    BottomTab.entries.forEach { tab ->
                        NavigationBarItem(
                            selected = selectedTab == tab,
                            onClick = { screenModel.onIntent(HomeIntent.SelectTab(tab)) },
                            icon = { Text(text = tab.emoji, style = MaterialTheme.typography.titleLarge) },
                            label = { Text(stringResource(tab.labelRes)) }
                        )
                    }
                }
            }
        ) { paddingValues ->
            Box(
                modifier = Modifier
                    .padding(paddingValues)
                    .fillMaxSize()
            ) {
                when (selectedTab) {
                    BottomTab.HOME -> HomeDashboardContent(
                        state = state,
                        screenModel = screenModel,
                        navigator = navigator,
                        onTabChange = { screenModel.onIntent(HomeIntent.SelectTab(it)) }
                    )
                    BottomTab.INSIGHTS -> InsightsScreenContent(userId = state.user?.id ?: "")
                    BottomTab.TOOLS -> ToolsScreenContent()
                    BottomTab.JOURNAL -> JournalScreenContent(
                        userId = state.user?.id ?: "",
                        navigator = navigator
                    )
                    BottomTab.PROFILE -> ProfileScreenContent(user = state.user)
                }
            }
        }
    }
}

@Composable
private fun HomeDashboardContent(
    state: HomeState,
    screenModel: HomeScreenModel,
    navigator: cafe.adriel.voyager.navigator.Navigator,
    onTabChange: (BottomTab) -> Unit
) {
    if (state.isLoading) {
        LoadingContent()
        return
    }

    val greeting = buildGreeting(state.user?.displayName ?: "")

    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = Dimens.spaceLg)
    ) {
        item {
            Spacer(Modifier.height(Dimens.spaceXxl))

            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(Dimens.radiusXl))
                    .background(Brush.horizontalGradient(listOf(GradientStart, GradientEnd)))
                    .padding(Dimens.spaceXxl)
            ) {
                Column {
                    Text(
                        text = greeting,
                        style = MaterialTheme.typography.headlineSmall,
                        color = Color.White
                    )
                    if (state.streakDays > 0) {
                        Spacer(Modifier.height(Dimens.spaceSm))
                        StreakWidget(streakDays = state.streakDays)
                    }
                }
            }
            Spacer(Modifier.height(Dimens.spaceXl))
        }

        item {
            DailyPlanCard(
                plan = state.dailyPlan,
                isLoading = state.isPlanLoading,
                error = state.planError,
                onToggle = { item, done -> screenModel.onIntent(HomeIntent.TogglePlanItem(item.id, done)) },
                onAction = { item ->
                    when (item.action) {
                        PlanAction.BREATHING -> navigator.push(BreathingExerciseScreen(BreathingExercise.FOUR_SEVEN_EIGHT))
                        PlanAction.JOURNAL -> onTabChange(BottomTab.JOURNAL)
                        PlanAction.CHAT -> {
                            val checkpointId = item.checkpointId
                            if (checkpointId != null) {
                                navigator.openChatFor(checkpointId, item.text)
                            } else {
                                navigator.push(ChatScreen())
                            }
                        }
                        // The mood check-in card sits just below the plan on this screen.
                        PlanAction.MOOD, PlanAction.NONE -> Unit
                    }
                },
                onRetry = { screenModel.onIntent(HomeIntent.RetryPlan) }
            )
            Spacer(Modifier.height(Dimens.spaceXl))
        }

        if (!state.hasTodayEntry) {
            item {
                DailyCheckInCard(
                    onMoodSelected = { mood ->
                        screenModel.onIntent(HomeIntent.LogMood(mood))
                    }
                )
                Spacer(Modifier.height(Dimens.spaceXl))
            }
        } else {
            state.recentMoodEntries.firstOrNull()?.let { todayEntry ->
                item {
                    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
                        Row(
                            modifier = Modifier.padding(Dimens.spaceLg),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(text = todayEntry.mood.emoji, style = MaterialTheme.typography.headlineLarge)
                            Spacer(Modifier.width(Dimens.spaceMd))
                            Column {
                                Text(
                                    stringResource(Res.string.home_todays_mood),
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f)
                                )
                                Text(
                                    todayEntry.mood.localizedLabel(),
                                    style = MaterialTheme.typography.titleMedium
                                )
                            }
                        }
                    }
                    Spacer(Modifier.height(Dimens.spaceXl))
                }
            }
        }

        item {
            SectionTitle(stringResource(Res.string.home_quick_actions))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(Dimens.spaceMd)
            ) {
                PsychologyCard(
                    modifier = Modifier
                        .weight(1f)
                        .height(Dimens.space5xl + Dimens.spaceXxl),
                    onClick = { navigator.push(ChatScreen()) }
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(Dimens.spaceMd),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text("💬", style = MaterialTheme.typography.headlineMedium)
                        Spacer(Modifier.height(Dimens.spaceXs))
                        Text(
                            stringResource(Res.string.home_action_chat),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                }
                PsychologyCard(
                    modifier = Modifier
                        .weight(1f)
                        .height(Dimens.space5xl + Dimens.spaceXxl),
                    onClick = { onTabChange(BottomTab.JOURNAL) }
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(Dimens.spaceMd),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text("📔", style = MaterialTheme.typography.headlineMedium)
                        Spacer(Modifier.height(Dimens.spaceXs))
                        Text(
                            stringResource(Res.string.home_action_journal),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                }
                PsychologyCard(
                    modifier = Modifier
                        .weight(1f)
                        .height(Dimens.space5xl + Dimens.spaceXxl),
                    onClick = { navigator.push(CheckpointsScreen()) }
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(Dimens.spaceMd),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text("🏁", style = MaterialTheme.typography.headlineMedium)
                        Spacer(Modifier.height(Dimens.spaceXs))
                        Text(
                            stringResource(Res.string.home_action_checkpoints),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                }
            }
            Spacer(Modifier.height(Dimens.spaceXl))
        }

        item { SectionTitle(stringResource(Res.string.home_recent_moods)) }

        if (state.recentMoodEntries.isEmpty()) {
            item {
                EmptyState(
                    icon = "😐",
                    message = stringResource(Res.string.home_empty_moods_title),
                    description = stringResource(Res.string.home_empty_moods_description)
                )
            }
        } else {
            items(state.recentMoodEntries) { entry ->
                MoodEntryItem(entry = entry)
                Spacer(Modifier.height(Dimens.spaceSm))
            }
        }

        item { Spacer(Modifier.height(Dimens.spaceLg)) }
    }
}

@Composable
private fun MoodEntryItem(entry: MoodEntry) {
    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.padding(Dimens.spaceLg),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(text = entry.mood.emoji, style = MaterialTheme.typography.headlineMedium)
            Spacer(Modifier.width(Dimens.spaceMd))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = entry.mood.localizedLabel(),
                    style = MaterialTheme.typography.titleMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                if (entry.note.isNotBlank()) {
                    Text(
                        text = entry.note,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f),
                        maxLines = 1
                    )
                }
            }
            Spacer(Modifier.width(Dimens.spaceSm))
            Text(
                text = formatTimestamp(entry.timestamp),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f)
            )
        }
    }
}

@Composable
private fun buildGreeting(name: String): String {
    val hour = Clock.System.now()
        .toLocalDateTime(TimeZone.currentSystemDefault()).hour
    val timeOfDay = stringResource(
        when {
            hour < 12 -> Res.string.home_greeting_morning
            hour < 17 -> Res.string.home_greeting_afternoon
            else -> Res.string.home_greeting_evening
        }
    )
    return if (name.isNotBlank()) stringResource(Res.string.home_greeting_with_name, timeOfDay, name) else timeOfDay
}

private fun formatTimestamp(timestamp: Long): String {
    val dateTime = Instant.fromEpochMilliseconds(timestamp)
        .toLocalDateTime(TimeZone.currentSystemDefault())
    return "${dateTime.dayOfMonth}/${dateTime.monthNumber}"
}
