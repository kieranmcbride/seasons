package app.microseasons

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.sp
import app.microseasons.ui.CalendarScreen
import app.microseasons.ui.LaunchSequence
import app.microseasons.ui.MicroseasonsTheme
import app.microseasons.ui.SeasonScreen
import java.time.LocalDate

class MainActivity : ComponentActivity() {

    /** Refreshed on every resume so the app always shows the actual current day. */
    private val today = mutableStateOf(LocalDate.now())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MicroseasonsTheme {
                LaunchSequence { App(today.value) }
            }
        }
    }

    override fun onResume() {
        super.onResume()
        today.value = LocalDate.now()
    }
}

@Composable
fun App(today: LocalDate) {
    val cycle = remember(today) { SolarCalendar.cycleContaining(today) }
    val currentIndex = remember(today) { SolarCalendar.koIndexOn(today) }

    var tab by rememberSaveable { mutableIntStateOf(0) }           // 0 = Today, 1 = Calendar
    var opened by rememberSaveable { mutableStateOf<Int?>(null) }  // season opened from Calendar

    // A new day always brings you back to Today.
    var lastDay by rememberSaveable { mutableStateOf(today.toEpochDay()) }
    LaunchedEffect(today) {
        if (today.toEpochDay() != lastDay) {
            lastDay = today.toEpochDay()
            tab = 0
            opened = null
        }
    }

    BackHandler(enabled = opened != null) { opened = null }
    BackHandler(enabled = opened == null && tab == 1) { tab = 0 }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        bottomBar = {
            NavigationBar(containerColor = MaterialTheme.colorScheme.surfaceVariant) {
                NavigationBarItem(
                    selected = tab == 0,
                    onClick = { tab = 0; opened = null },
                    icon = { Text("今", fontSize = 20.sp) },
                    label = { Text("Today") },
                )
                NavigationBarItem(
                    selected = tab == 1,
                    onClick = { tab = 1; opened = null },
                    icon = { Text("暦", fontSize = 20.sp) },
                    label = { Text("Calendar") },
                )
            }
        },
    ) { padding ->
        Box(Modifier.padding(padding)) {
            val open = opened
            when {
                tab == 1 && open != null -> SeasonScreen(open, cycle, today, onBack = { opened = null })
                tab == 1 -> CalendarScreen(cycle, currentIndex, onOpen = { opened = it })
                else -> SeasonScreen(currentIndex, cycle, today)
            }
        }
    }
}
