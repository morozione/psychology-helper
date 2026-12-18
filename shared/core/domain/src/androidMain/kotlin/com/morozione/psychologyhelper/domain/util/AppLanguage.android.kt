package com.morozione.psychologyhelper.domain.util

import java.util.Locale

actual fun deviceLanguageCode(): String = Locale.getDefault().language
