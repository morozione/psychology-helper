package com.morozione.psychologyhelper.feature.chat

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.usecase.chat.SessionOutcome
import com.morozione.psychologyhelper.ui.component.PsychologyButton
import com.morozione.psychologyhelper.ui.component.PsychologyCard
import com.morozione.psychologyhelper.ui.component.PsychologyOutlinedButton
import com.morozione.psychologyhelper.ui.component.SectionTitle
import com.morozione.psychologyhelper.ui.theme.Dimens

@Composable
internal fun SessionOutcomeContent(
    outcome: SessionOutcome,
    onStartNew: () -> Unit,
    onOpenCheckpoints: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(Dimens.spaceLg)
    ) {
        SectionTitle("Conversation summary")
        PsychologyCard(modifier = Modifier.fillMaxWidth()) {
            Text(
                text = outcome.session.summary.ifBlank { "Your conversation has been saved." },
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(Dimens.spaceLg)
            )
        }

        if (outcome.session.riskFlag) {
            Spacer(Modifier.height(Dimens.spaceLg))
            SupportCard()
        }

        if (outcome.checkpoints.isNotEmpty()) {
            Spacer(Modifier.height(Dimens.spaceLg))
            SectionTitle("New checkpoints")
            Column(verticalArrangement = Arrangement.spacedBy(Dimens.spaceSm)) {
                outcome.checkpoints.forEach { CheckpointSummaryRow(it) }
            }
        }

        Spacer(Modifier.height(Dimens.spaceXl))
        PsychologyButton(
            text = "Start a new conversation",
            onClick = onStartNew,
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(Modifier.height(Dimens.spaceSm))
        PsychologyOutlinedButton(
            text = "Open checkpoints",
            onClick = onOpenCheckpoints,
            modifier = Modifier.fillMaxWidth()
        )
    }
}

@Composable
private fun CheckpointSummaryRow(checkpoint: Checkpoint) {
    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
        Row(modifier = Modifier.padding(Dimens.spaceMd)) {
            Text(checkpoint.type.emoji, style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.width(Dimens.spaceSm))
            Column {
                Text(checkpoint.title, style = MaterialTheme.typography.titleSmall)
                if (checkpoint.details.isNotBlank()) {
                    Text(
                        text = checkpoint.details,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                    )
                }
            }
        }
    }
}

@Composable
internal fun SupportCard() {
    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(Dimens.spaceLg)) {
            Text("💛 You don't have to handle this alone", style = MaterialTheme.typography.titleSmall)
            Spacer(Modifier.height(Dimens.spaceXs))
            Text(
                text = "It sounds like you're going through something really hard. Please reach out to " +
                    "someone you trust or a mental-health professional. If you are in immediate danger, " +
                    "call your local emergency number right now.",
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}
