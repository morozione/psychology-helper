package com.morozione.psychologyhelper.domain.entity

data class SessionAnalysis(
    val summary: String,
    val riskFlag: Boolean,
    val checkpoints: List<CheckpointDraft>
)
