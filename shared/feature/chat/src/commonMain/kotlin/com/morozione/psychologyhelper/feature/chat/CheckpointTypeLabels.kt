package com.morozione.psychologyhelper.feature.chat

import com.morozione.psychologyhelper.domain.entity.CheckpointType
import com.morozione.psychologyhelper.feature.chat.resources.Res
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_type_action
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_type_insight
import com.morozione.psychologyhelper.feature.chat.resources.checkpoints_type_topic
import org.jetbrains.compose.resources.StringResource

// CheckpointType.label stays English because it is part of the AI prompt; this is the on-screen translation.
internal val CheckpointType.labelRes: StringResource
    get() = when (this) {
        CheckpointType.TOPIC -> Res.string.checkpoints_type_topic
        CheckpointType.ACTION -> Res.string.checkpoints_type_action
        CheckpointType.INSIGHT -> Res.string.checkpoints_type_insight
    }
