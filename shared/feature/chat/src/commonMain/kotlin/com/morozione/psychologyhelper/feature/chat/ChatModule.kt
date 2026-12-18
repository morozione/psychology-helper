package com.morozione.psychologyhelper.feature.chat

import org.koin.dsl.module

val chatModule = module {
    factory { params ->
        ChatScreenModel(
            chatRepository = get(),
            getCurrentUserUseCase = get(),
            resumeChat = get(),
            finishChatSession = get(),
            buildAssistantContext = get(),
            initialFocus = params.getOrNull<ChatFocus>()
        )
    }
    factory { CheckpointsScreenModel(get(), get()) }
}
