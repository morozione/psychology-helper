package com.morozione.psychologyhelper.feature.home

import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import cafe.adriel.voyager.navigator.LocalNavigator
import cafe.adriel.voyager.navigator.currentOrThrow
import com.morozione.psychologyhelper.feature.home.resources.Res
import com.morozione.psychologyhelper.feature.home.resources.tools_body_scan_description
import com.morozione.psychologyhelper.feature.home.resources.tools_body_scan_title
import com.morozione.psychologyhelper.feature.home.resources.tools_box_breathing_description
import com.morozione.psychologyhelper.feature.home.resources.tools_box_breathing_title
import com.morozione.psychologyhelper.feature.home.resources.tools_breathing_478_description
import com.morozione.psychologyhelper.feature.home.resources.tools_breathing_478_title
import com.morozione.psychologyhelper.feature.home.resources.tools_dialog_body
import com.morozione.psychologyhelper.feature.home.resources.tools_dialog_ok
import com.morozione.psychologyhelper.feature.home.resources.tools_dialog_title
import com.morozione.psychologyhelper.feature.home.resources.tools_gratitude_description
import com.morozione.psychologyhelper.feature.home.resources.tools_gratitude_title
import com.morozione.psychologyhelper.feature.home.resources.tools_grounding_description
import com.morozione.psychologyhelper.feature.home.resources.tools_grounding_title
import com.morozione.psychologyhelper.feature.home.resources.tools_title
import com.morozione.psychologyhelper.ui.component.Exercise
import com.morozione.psychologyhelper.ui.component.ExerciseCard
import com.morozione.psychologyhelper.ui.component.SectionTitle
import com.morozione.psychologyhelper.ui.theme.Dimens
import com.morozione.psychologyhelper.ui.theme.MoodGood
import com.morozione.psychologyhelper.ui.theme.MoodGreat
import com.morozione.psychologyhelper.ui.theme.MoodOkay
import com.morozione.psychologyhelper.ui.theme.PrimaryGreen
import com.morozione.psychologyhelper.ui.theme.SecondaryTeal
import org.jetbrains.compose.resources.StringResource
import org.jetbrains.compose.resources.pluralStringResource
import org.jetbrains.compose.resources.stringResource

private enum class ToolExercise(
    val titleRes: StringResource,
    val descriptionRes: StringResource,
    val emoji: String,
    val durationMinutes: Int,
    val color: Color,
    val breathing: BreathingExercise? = null
) {
    BREATHING_478(
        Res.string.tools_breathing_478_title, Res.string.tools_breathing_478_description,
        "🫁", 5, MoodGood, BreathingExercise.FOUR_SEVEN_EIGHT
    ),
    BOX_BREATHING(
        Res.string.tools_box_breathing_title, Res.string.tools_box_breathing_description,
        "⬜", 4, SecondaryTeal, BreathingExercise.BOX
    ),
    GROUNDING(Res.string.tools_grounding_title, Res.string.tools_grounding_description, "🌿", 3, PrimaryGreen),
    BODY_SCAN(Res.string.tools_body_scan_title, Res.string.tools_body_scan_description, "🧘", 7, MoodOkay),
    GRATITUDE(Res.string.tools_gratitude_title, Res.string.tools_gratitude_description, "🙏", 3, MoodGreat)
}

@Composable
fun ToolsScreenContent() {
    val navigator = LocalNavigator.currentOrThrow
    var dialogExercise by remember { mutableStateOf<ToolExercise?>(null) }

    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = Dimens.spaceLg)
    ) {
        item { Spacer(Modifier.height(Dimens.spaceXxl)) }
        item { SectionTitle(stringResource(Res.string.tools_title)) }
        item { Spacer(Modifier.height(Dimens.spaceSm)) }

        items(ToolExercise.entries) { exercise ->
            ExerciseCard(
                exercise = Exercise(
                    title = stringResource(exercise.titleRes),
                    description = stringResource(exercise.descriptionRes),
                    emoji = exercise.emoji,
                    durationMinutes = exercise.durationMinutes,
                    color = exercise.color
                ),
                onClick = {
                    val breathing = exercise.breathing
                    if (breathing != null) {
                        navigator.push(BreathingExerciseScreen(breathing))
                    } else {
                        dialogExercise = exercise
                    }
                }
            )
            Spacer(Modifier.height(Dimens.spaceSm))
        }

        item { Spacer(Modifier.height(Dimens.spaceLg)) }
    }

    dialogExercise?.let { exercise ->
        AlertDialog(
            onDismissRequest = { dialogExercise = null },
            title = { Text(stringResource(Res.string.tools_dialog_title, exercise.emoji, stringResource(exercise.titleRes))) },
            text = {
                Text(
                    pluralStringResource(
                        Res.plurals.tools_dialog_body,
                        exercise.durationMinutes,
                        exercise.durationMinutes,
                        stringResource(exercise.descriptionRes)
                    ),
                    style = MaterialTheme.typography.bodyMedium
                )
            },
            confirmButton = {
                TextButton(onClick = { dialogExercise = null }) {
                    Text(stringResource(Res.string.tools_dialog_ok))
                }
            }
        )
    }
}
