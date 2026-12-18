package com.morozione.psychologyhelper.ui.util

import androidx.compose.runtime.Composable
import com.morozione.psychologyhelper.domain.entity.Mood
import com.morozione.psychologyhelper.ui.component.BreathingPhase
import com.morozione.psychologyhelper.ui.resources.Res
import com.morozione.psychologyhelper.ui.resources.breathing_exhale
import com.morozione.psychologyhelper.ui.resources.breathing_hold
import com.morozione.psychologyhelper.ui.resources.breathing_inhale
import com.morozione.psychologyhelper.ui.resources.mood_bad
import com.morozione.psychologyhelper.ui.resources.mood_good
import com.morozione.psychologyhelper.ui.resources.mood_great
import com.morozione.psychologyhelper.ui.resources.mood_okay
import com.morozione.psychologyhelper.ui.resources.mood_terrible
import org.jetbrains.compose.resources.StringResource
import org.jetbrains.compose.resources.stringResource

// Domain enums keep English labels for AI prompts; these give the on-screen translation.

val Mood.labelRes: StringResource
    get() = when (this) {
        Mood.GREAT -> Res.string.mood_great
        Mood.GOOD -> Res.string.mood_good
        Mood.OKAY -> Res.string.mood_okay
        Mood.BAD -> Res.string.mood_bad
        Mood.TERRIBLE -> Res.string.mood_terrible
    }

@Composable
fun Mood.localizedLabel(): String = stringResource(labelRes)

@Composable
fun BreathingPhase.localizedInstruction(): String = stringResource(
    when (this) {
        BreathingPhase.INHALE -> Res.string.breathing_inhale
        BreathingPhase.HOLD -> Res.string.breathing_hold
        BreathingPhase.EXHALE -> Res.string.breathing_exhale
    }
)
