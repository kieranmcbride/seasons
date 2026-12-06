package app.microseasons.ui

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.offset
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * The opening: 季節 ("seasons") fades in like ink soaking into paper, holds,
 * then dissolves while [content] rises into view. Plays once per app launch.
 */
@Composable
fun LaunchSequence(content: @Composable () -> Unit) {
    var playing by rememberSaveable { mutableStateOf(true) }
    val ink = remember { Animatable(0f) }
    val veil = remember { Animatable(if (playing) 1f else 0f) }
    val shown = remember { Animatable(if (playing) 0f else 1f) }

    LaunchedEffect(Unit) {
        if (!playing) return@LaunchedEffect
        delay(500)
        ink.animateTo(1f, tween(1800, easing = FastOutSlowInEasing))
        delay(800)
        coroutineScope {
            launch { veil.animateTo(0f, tween(1100, easing = FastOutSlowInEasing)) }
            launch {
                delay(100)
                shown.animateTo(1f, tween(1400, easing = LinearOutSlowInEasing))
            }
        }
        playing = false
    }

    Box(Modifier.fillMaxSize()) {
        Box(
            Modifier
                .fillMaxSize()
                .graphicsLayer {
                    alpha = shown.value
                    val s = 1.015f - 0.015f * shown.value
                    scaleX = s
                    scaleY = s
                }
        ) { content() }

        if (veil.value > 0f) {
            Box(
                Modifier
                    .fillMaxSize()
                    .graphicsLayer { alpha = veil.value }
                    .background(MaterialTheme.colorScheme.background),
                contentAlignment = Alignment.Center,
            ) {
                Column(
                    Modifier
                        .offset(y = (-20).dp)
                        .graphicsLayer { alpha = ink.value }
                        .blur((8f * (1f - ink.value)).dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    // Written top to bottom, as on a scroll.
                    Text("季", fontFamily = FontFamily.Serif, fontSize = 60.sp, color = MaterialTheme.colorScheme.onBackground)
                    Text("節", fontFamily = FontFamily.Serif, fontSize = 60.sp, color = MaterialTheme.colorScheme.onBackground)
                }
            }
        }
    }
}
