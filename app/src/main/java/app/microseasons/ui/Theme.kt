package app.microseasons.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import app.microseasons.Season

private val Washi = Color(0xFFF5F0E6)      // paper
private val Sumi = Color(0xFF2B2B2B)       // ink
private val Shu = Color(0xFFB5452B)        // vermilion seal
private val NightPaper = Color(0xFF1C1B19)
private val NightInk = Color(0xFFE8E2D6)

private val Light = lightColorScheme(
    primary = Shu,
    onPrimary = Washi,
    background = Washi,
    onBackground = Sumi,
    surface = Washi,
    onSurface = Sumi,
    surfaceVariant = Color(0xFFEAE3D5),
    onSurfaceVariant = Color(0xFF6B655B),
    secondaryContainer = Color(0xFFE6D9C6),
    outlineVariant = Color(0xFFD8CFBF),
)

private val Dark = darkColorScheme(
    primary = Color(0xFFE07A5F),
    onPrimary = NightPaper,
    background = NightPaper,
    onBackground = NightInk,
    surface = NightPaper,
    onSurface = NightInk,
    surfaceVariant = Color(0xFF2A2825),
    onSurfaceVariant = Color(0xFFA49D90),
    secondaryContainer = Color(0xFF3A342C),
    outlineVariant = Color(0xFF3A3731),
)

/** Muted accent colour for each season. */
fun Season.accent(dark: Boolean): Color = when (this) {
    Season.SPRING -> if (dark) Color(0xFFE3A3AE) else Color(0xFFB8647A) // sakura
    Season.SUMMER -> if (dark) Color(0xFF93C08E) else Color(0xFF4F7F4C) // young leaf
    Season.AUTUMN -> if (dark) Color(0xFFE0A06B) else Color(0xFFA8551F) // maple
    Season.WINTER -> if (dark) Color(0xFF9DB6D0) else Color(0xFF46627F) // indigo
}

@Composable
fun MicroseasonsTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = if (isSystemInDarkTheme()) Dark else Light,
        content = content,
    )
}
