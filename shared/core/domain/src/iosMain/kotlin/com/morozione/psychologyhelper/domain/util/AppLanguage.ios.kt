package com.morozione.psychologyhelper.domain.util

import platform.Foundation.NSBundle

// The bundle's preferred localization honours both the device language and the per-app language
// setting, limited to the languages declared in Info.plist (CFBundleLocalizations).
actual fun deviceLanguageCode(): String =
    (NSBundle.mainBundle.preferredLocalizations.firstOrNull() as? String)
        ?.substringBefore('-')
        ?: "en"
