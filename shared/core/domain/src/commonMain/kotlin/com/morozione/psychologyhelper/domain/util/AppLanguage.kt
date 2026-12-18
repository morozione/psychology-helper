package com.morozione.psychologyhelper.domain.util

/** Two-letter ISO 639-1 code of the language the OS currently uses for this app. */
expect fun deviceLanguageCode(): String

/** Languages the UI is translated into; anything else falls back to English. */
enum class AppLanguage(val code: String, val englishName: String) {
    ENGLISH("en", "English"),
    UKRAINIAN("uk", "Ukrainian");

    companion object {
        fun current(): AppLanguage =
            entries.firstOrNull { it.code == deviceLanguageCode().lowercase() } ?: ENGLISH
    }
}
