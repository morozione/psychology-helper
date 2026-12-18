package com.morozione.psychologyhelper.feature.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import cafe.adriel.voyager.core.screen.Screen
import cafe.adriel.voyager.koin.koinScreenModel
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.insights_ai_insight
import com.morozione.psychologyhelper.feature.home.resources.insights_best_mood
import com.morozione.psychologyhelper.feature.home.resources.insights_days_count
import com.morozione.psychologyhelper.feature.home.resources.insights_mood_stats
import com.morozione.psychologyhelper.feature.home.resources.insights_no_value
import com.morozione.psychologyhelper.feature.home.resources.insights_this_week
import com.morozione.psychologyhelper.feature.home.resources.insights_total_entries
import com.morozione.psychologyhelper.ui.component.InsightCard
import com.morozione.psychologyhelper.ui.component.SectionTitle
import com.morozione.psychologyhelper.ui.component.StatCard
import com.morozione.psychologyhelper.ui.component.WeekMoodChart
import com.morozione.psychologyhelper.ui.theme.Dimens
import com.morozione.psychologyhelper.ui.util.localizedLabel
import org.jetbrains.compose.resources.pluralStringResource
import org.jetbrains.compose.resources.stringResource

@Composable
fun Screen.InsightsScreenContent(userId: String) {
    val screenModel = koinScreenModel<InsightsScreenModel>()
    val state by screenModel.state.collectAsState()

    LaunchedEffect(userId) {
        screenModel.onIntent(InsightsIntent.Load(userId))
    }

    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = Dimens.spaceLg)
    ) {
        item { Spacer(Modifier.height(Dimens.spaceXxl)) }

        item { SectionTitle(stringResource(Res.string.insights_this_week)) }

        item {
            WeekMoodChart(
                entries = state.weekEntries,
                modifier = Modifier.padding(vertical = Dimens.spaceLg)
            )
        }

        item { Spacer(Modifier.height(Dimens.spaceLg)) }

        item { SectionTitle(stringResource(Res.string.insights_ai_insight)) }

        item {
            InsightCard(
                insight = state.weeklyInsight,
                isLoading = state.isLoadingInsight
            )
        }

        item { Spacer(Modifier.height(Dimens.spaceLg)) }

        item { SectionTitle(stringResource(Res.string.insights_mood_stats)) }

        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(Dimens.spaceSm)
            ) {
                StatCard(
                    label = stringResource(Res.string.insights_total_entries),
                    value = state.totalEntries.toString(),
                    emoji = "📝",
                    modifier = Modifier.weight(1f)
                )
                StatCard(
                    label = stringResource(Res.string.insights_best_mood),
                    value = state.bestMood?.localizedLabel() ?: stringResource(Res.string.insights_no_value),
                    emoji = "😄",
                    modifier = Modifier.weight(1f)
                )
                StatCard(
                    label = stringResource(Res.string.insights_this_week),
                    value = pluralStringResource(Res.plurals.insights_days_count, state.weekEntries.size, state.weekEntries.size),
                    emoji = "📅",
                    modifier = Modifier.weight(1f)
                )
            }
        }

        item { Spacer(Modifier.height(Dimens.spaceLg)) }
    }
}
