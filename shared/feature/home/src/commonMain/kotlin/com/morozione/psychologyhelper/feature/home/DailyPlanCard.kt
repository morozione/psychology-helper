package com.morozione.psychologyhelper.feature.home

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextDecoration
import com.morozione.psychologyhelper.domain.entity.DailyPlan
import com.morozione.psychologyhelper.domain.entity.DailyPlanItem
import com.morozione.psychologyhelper.domain.entity.PlanAction
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.plan_action_log
import com.morozione.psychologyhelper.feature.home.resources.plan_action_start
import com.morozione.psychologyhelper.feature.home.resources.plan_action_talk
import com.morozione.psychologyhelper.feature.home.resources.plan_action_write
import com.morozione.psychologyhelper.feature.home.resources.plan_all_done
import com.morozione.psychologyhelper.feature.home.resources.plan_error
import com.morozione.psychologyhelper.feature.home.resources.plan_loading
import com.morozione.psychologyhelper.feature.home.resources.plan_progress
import com.morozione.psychologyhelper.feature.home.resources.plan_retry
import com.morozione.psychologyhelper.feature.home.resources.plan_title
import com.morozione.psychologyhelper.ui.component.PsychologyCard
import com.morozione.psychologyhelper.ui.theme.Dimens
import org.jetbrains.compose.resources.StringResource
import org.jetbrains.compose.resources.stringResource

@Composable
internal fun DailyPlanCard(
    plan: DailyPlan?,
    isLoading: Boolean,
    error: String?,
    onToggle: (DailyPlanItem, Boolean) -> Unit,
    onAction: (DailyPlanItem) -> Unit,
    onRetry: () -> Unit,
    modifier: Modifier = Modifier
) {
    PsychologyCard(modifier = modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(Dimens.spaceLg)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    text = stringResource(Res.string.plan_title),
                    style = MaterialTheme.typography.titleMedium,
                    modifier = Modifier.weight(1f)
                )
                if (plan != null && plan.items.isNotEmpty()) {
                    Text(
                        text = stringResource(Res.string.plan_progress, plan.completedCount, plan.items.size),
                        style = MaterialTheme.typography.labelLarge,
                        color = MaterialTheme.colorScheme.primary
                    )
                }
            }

            when {
                isLoading && plan == null -> Row(
                    modifier = Modifier.padding(top = Dimens.spaceMd),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    CircularProgressIndicator(modifier = Modifier.height(Dimens.iconMd))
                    Spacer(Modifier.width(Dimens.spaceSm))
                    Text(
                        text = stringResource(Res.string.plan_loading),
                        style = MaterialTheme.typography.bodySmall
                    )
                }
                error != null && plan == null -> Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = stringResource(Res.string.plan_error),
                        style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.weight(1f)
                    )
                    TextButton(onClick = onRetry) { Text(stringResource(Res.string.plan_retry)) }
                }
                plan != null -> {
                    Spacer(Modifier.height(Dimens.spaceSm))
                    LinearProgressIndicator(
                        progress = { if (plan.items.isEmpty()) 0f else plan.completedCount / plan.items.size.toFloat() },
                        modifier = Modifier.fillMaxWidth()
                    )
                    Spacer(Modifier.height(Dimens.spaceXs))
                    plan.items.forEach { item ->
                        PlanItemRow(item = item, onToggle = onToggle, onAction = onAction)
                    }
                    if (plan.items.isNotEmpty() && plan.completedCount == plan.items.size) {
                        Text(
                            text = stringResource(Res.string.plan_all_done),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun PlanItemRow(
    item: DailyPlanItem,
    onToggle: (DailyPlanItem, Boolean) -> Unit,
    onAction: (DailyPlanItem) -> Unit
) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Checkbox(checked = item.isDone, onCheckedChange = { onToggle(item, it) })
        Text(
            text = item.text,
            style = MaterialTheme.typography.bodyMedium,
            textDecoration = if (item.isDone) TextDecoration.LineThrough else null,
            color = if (item.isDone) {
                MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f)
            } else {
                MaterialTheme.colorScheme.onSurface
            },
            modifier = Modifier.weight(1f)
        )
        actionLabel(item.action)?.takeIf { !item.isDone }?.let { label ->
            TextButton(onClick = { onAction(item) }) { Text(stringResource(label)) }
        }
    }
}

private fun actionLabel(action: PlanAction): StringResource? = when (action) {
    PlanAction.BREATHING -> Res.string.plan_action_start
    PlanAction.JOURNAL -> Res.string.plan_action_write
    PlanAction.CHAT -> Res.string.plan_action_talk
    PlanAction.MOOD -> Res.string.plan_action_log
    PlanAction.NONE -> null
}
