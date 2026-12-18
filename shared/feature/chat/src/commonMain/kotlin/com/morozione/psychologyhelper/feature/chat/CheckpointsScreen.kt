package com.morozione.psychologyhelper.feature.chat

import com.morozione.psychologyhelper.feature.chat.resources.Res
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_back_cd
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_completed_section
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_discuss
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_dismiss
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_done
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_empty_description
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_empty_title
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_nothing_open
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_open_section
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_reopen
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_title
import org.jetbrains.compose.resources.pluralStringResource
import org.jetbrains.compose.resources.stringResource
import androidx.compose.foundation.layout.Arrangement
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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextDecoration
import cafe.adriel.voyager.core.screen.Screen
import cafe.adriel.voyager.koin.koinScreenModel
import cafe.adriel.voyager.navigator.LocalNavigator
import cafe.adriel.voyager.navigator.Navigator
import cafe.adriel.voyager.navigator.currentOrThrow
import com.morozione.psychologyhelper.domain.entity.Checkpoint
import com.morozione.psychologyhelper.domain.entity.CheckpointStatus
import com.morozione.psychologyhelper.ui.component.EmptyState
import com.morozione.psychologyhelper.ui.component.ErrorContent
import com.morozione.psychologyhelper.ui.component.LoadingContent
import com.morozione.psychologyhelper.ui.component.PsychologyCard
import com.morozione.psychologyhelper.ui.component.SectionTitle
import com.morozione.psychologyhelper.ui.theme.Dimens

/**
 * Opens a chat focused on a checkpoint. Any chat/checkpoint screens already on the stack are popped
 * first: their screen model would otherwise keep a session the new chat has just closed.
 */
fun Navigator.openChatFor(checkpointId: String, title: String) {
    popUntil { it !is ChatScreen && it !is CheckpointsScreen }
    push(ChatScreen(focusCheckpointId = checkpointId, focusTitle = title))
}

class CheckpointsScreen : Screen {

    @OptIn(ExperimentalMaterial3Api::class)
    @Composable
    override fun Content() {
        val navigator = LocalNavigator.currentOrThrow
        val screenModel = koinScreenModel<CheckpointsScreenModel>()
        val state by screenModel.state.collectAsState()
        val snackbarHostState = remember { SnackbarHostState() }

        LaunchedEffect(Unit) {
            screenModel.effects.collect { effect ->
                when (effect) {
                    is CheckpointsEffect.ShowError -> snackbarHostState.showSnackbar(effect.message)
                }
            }
        }

        Scaffold(
            topBar = {
                TopAppBar(
                    title = { Text(stringResource(Res.string.checkpoints_title), style = MaterialTheme.typography.titleMedium) },
                    navigationIcon = {
                        IconButton(onClick = { navigator.pop() }) {
                            Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = stringResource(Res.string.checkpoints_back_cd))
                        }
                    }
                )
            },
            snackbarHost = { SnackbarHost(snackbarHostState) }
        ) { paddingValues ->
            when {
                state.isLoading -> LoadingContent()
                state.error != null -> ErrorContent(
                    message = state.error!!,
                    onRetry = { screenModel.onIntent(CheckpointsIntent.Retry) }
                )
                state.open.isEmpty() && state.resolved.isEmpty() -> EmptyState(
                    icon = "🏁",
                    message = stringResource(Res.string.checkpoints_empty_title),
                    description = stringResource(Res.string.checkpoints_empty_description),
                    modifier = Modifier.padding(paddingValues)
                )
                else -> LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(paddingValues)
                        .padding(horizontal = Dimens.spaceLg),
                    verticalArrangement = Arrangement.spacedBy(Dimens.spaceSm)
                ) {
                    item { SectionTitle(pluralStringResource(Res.plurals.checkpoints_open_section, state.open.size, state.open.size)) }
                    if (state.open.isEmpty()) {
                        item {
                            Text(
                                text = stringResource(Res.string.checkpoints_nothing_open),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f)
                            )
                        }
                    }
                    items(state.open, key = { it.id }) { checkpoint ->
                        OpenCheckpointCard(
                            checkpoint = checkpoint,
                            onDiscuss = { navigator.openChatFor(checkpoint.id, checkpoint.title) },
                            onDone = {
                                screenModel.onIntent(CheckpointsIntent.SetStatus(checkpoint.id, CheckpointStatus.DONE))
                            },
                            onDismiss = {
                                screenModel.onIntent(CheckpointsIntent.SetStatus(checkpoint.id, CheckpointStatus.DISMISSED))
                            }
                        )
                    }
                    if (state.resolved.isNotEmpty()) {
                        item {
                            Spacer(Modifier.height(Dimens.spaceMd))
                            SectionTitle(stringResource(Res.string.checkpoints_completed_section))
                        }
                        items(state.resolved, key = { it.id }) { checkpoint ->
                            ResolvedCheckpointCard(
                                checkpoint = checkpoint,
                                onReopen = {
                                    screenModel.onIntent(CheckpointsIntent.SetStatus(checkpoint.id, CheckpointStatus.OPEN))
                                }
                            )
                        }
                    }
                    item { Spacer(Modifier.height(Dimens.spaceLg)) }
                }
            }
        }
    }
}

@Composable
private fun OpenCheckpointCard(
    checkpoint: Checkpoint,
    onDiscuss: () -> Unit,
    onDone: () -> Unit,
    onDismiss: () -> Unit
) {
    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(Dimens.spaceMd)) {
            Row(verticalAlignment = Alignment.Top) {
                Text(checkpoint.type.emoji, style = MaterialTheme.typography.titleMedium)
                Spacer(Modifier.width(Dimens.spaceSm))
                Column(modifier = Modifier.weight(1f)) {
                    Text(checkpoint.title, style = MaterialTheme.typography.titleSmall)
                    Text(
                        text = stringResource(checkpoint.type.labelRes),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary
                    )
                    if (checkpoint.details.isNotBlank()) {
                        Spacer(Modifier.height(Dimens.spaceXxs))
                        Text(
                            text = checkpoint.details,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.7f)
                        )
                    }
                }
            }
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.End
            ) {
                TextButton(onClick = onDismiss) { Text(stringResource(Res.string.checkpoints_dismiss)) }
                TextButton(onClick = onDone) { Text(stringResource(Res.string.checkpoints_done)) }
                TextButton(onClick = onDiscuss) { Text(stringResource(Res.string.checkpoints_discuss)) }
            }
        }
    }
}

@Composable
private fun ResolvedCheckpointCard(checkpoint: Checkpoint, onReopen: () -> Unit) {
    PsychologyCard(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.padding(horizontal = Dimens.spaceMd, vertical = Dimens.spaceXs),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = if (checkpoint.status == CheckpointStatus.DONE) "✅" else "➖",
                style = MaterialTheme.typography.bodyMedium
            )
            Spacer(Modifier.width(Dimens.spaceSm))
            Text(
                text = checkpoint.title,
                style = MaterialTheme.typography.bodyMedium,
                textDecoration = TextDecoration.LineThrough,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f),
                modifier = Modifier.weight(1f)
            )
            TextButton(onClick = onReopen) { Text(stringResource(Res.string.checkpoints_reopen)) }
        }
    }
}
