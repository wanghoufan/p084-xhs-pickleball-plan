package com.wanghoufan.pickleball

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val Bg = Color(0xFFF3F6F5)
val Card = Color(0xFFFFFFFF)
val Line = Color(0xFFE1E8E5)
val TextMain = Color(0xFF16211D)
val Muted = Color(0xFF5F7269)
val Accent = Color(0xFF0E7C5A)
val AccentWeak = Color(0xFFE6F3EE)
val SummaryText = Color(0xFF22332C)
val Placeholder = Color(0xFF93A29C)

@Composable
fun PickleTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = lightColorScheme(
            primary = Accent,
            onPrimary = Color.White,
            background = Bg,
            surface = Card,
            onSurface = TextMain,
            outline = Line
        ),
        content = content
    )
}
