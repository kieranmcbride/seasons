package app.microseasons.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.microseasons.Paintings
import app.microseasons.Seasons
import app.microseasons.SolarCalendar
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.time.temporal.ChronoUnit

private val shortDate = DateTimeFormatter.ofPattern("MMM d")

/**
 * One microseason: names at the top, its painting in the middle, dates at the bottom.
 * Shown on Today (no [onBack]) and when a season is opened from the Calendar.
 */
@Composable
fun SeasonScreen(
    index: Int,
    cycle: SolarCalendar.Cycle,
    today: LocalDate,
    onBack: (() -> Unit)? = null,
) {
    val ko = Seasons.ko[index]
    val sekki = ko.sekki
    val dark = isSystemInDarkTheme()
    val accent = sekki.season.accent(dark)
    val muted = MaterialTheme.colorScheme.onSurfaceVariant
    val start = cycle.startOf(index)
    val end = cycle.lastDayOf(index)
    val isCurrent = !today.isBefore(start) && !today.isAfter(end)

    Column(
        modifier = Modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (onBack != null) {
            Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp)) {
                TextButton(onClick = onBack) { Text("← Calendar") }
            }
        } else {
            Spacer(Modifier.height(28.dp))
        }

        // Names
        Column(
            Modifier.padding(horizontal = 28.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(
                "${sekki.season.kanji} ${sekki.season.english.uppercase()}  ·  ${sekki.kanji} ${sekki.romaji}",
                color = accent,
                fontSize = 12.sp,
                letterSpacing = 1.5.sp,
                textAlign = TextAlign.Center,
            )
            Text(sekki.english, color = muted, fontSize = 12.sp)
            Spacer(Modifier.height(18.dp))
            Text(
                ko.kanji,
                fontFamily = FontFamily.Serif,
                fontWeight = FontWeight.Medium,
                fontSize = 58.sp,
                lineHeight = 66.sp,
                letterSpacing = 2.sp,
                textAlign = TextAlign.Center,
            )
            Spacer(Modifier.height(6.dp))
            Text(ko.romaji, fontStyle = FontStyle.Italic, fontSize = 14.sp, color = muted, textAlign = TextAlign.Center)
            Spacer(Modifier.height(8.dp))
            Text(
                ko.english,
                fontFamily = FontFamily.Serif,
                fontSize = 24.sp,
                lineHeight = 30.sp,
                textAlign = TextAlign.Center,
            )
        }

        // Painting
        Box(
            Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 24.dp, vertical = 12.dp),
            contentAlignment = Alignment.Center,
        ) {
            Image(
                painter = painterResource(Paintings.ids[index]),
                contentDescription = "Watercolor painting: ${ko.english}",
                contentScale = ContentScale.Fit,
                modifier = Modifier
                    .aspectRatio(340f / 320f)
                    .then(
                        // On a dark background the painting sits on a paper card.
                        if (dark) Modifier.clip(RoundedCornerShape(20.dp)).background(Color(0xFFF5F0E6))
                        else Modifier
                    ),
            )
        }

        // Dates
        Column(
            Modifier.padding(start = 28.dp, end = 28.dp, bottom = 22.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            Text(
                "${start.format(shortDate)} – ${end.format(shortDate)}",
                fontSize = 14.sp,
                color = MaterialTheme.colorScheme.onBackground.copy(alpha = 0.8f),
            )
            if (isCurrent) {
                val day = ChronoUnit.DAYS.between(start, today).toInt() + 1
                val length = cycle.lengthOf(index)
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    repeat(length) { i ->
                        Box(
                            Modifier
                                .size(10.dp)
                                .background(
                                    if (i < day) accent else MaterialTheme.colorScheme.outlineVariant,
                                    CircleShape,
                                )
                        )
                    }
                }
                Text("Day $day of $length", fontSize = 12.sp, color = muted)
            }
        }
    }
}

/** All 24 solar terms and 72 microseasons in order, grouped by term. */
@Composable
fun CalendarScreen(
    cycle: SolarCalendar.Cycle,
    currentIndex: Int,
    onOpen: (Int) -> Unit,
) {
    val dark = isSystemInDarkTheme()
    val listState = rememberLazyListState(
        // Each term = 1 header + 3 rows, after the title item.
        initialFirstVisibleItemIndex = (currentIndex / 3) * 4,
    )
    LazyColumn(state = listState, modifier = Modifier.fillMaxSize()) {
        item {
            Text(
                "季節  ·  ${cycle.startOf(0).year}–${cycle.starts.last().year}",
                style = MaterialTheme.typography.titleMedium,
                modifier = Modifier.padding(start = 24.dp, top = 20.dp, bottom = 4.dp),
            )
            Text(
                "Dates are calculated from the sun's position and can differ by a day from printed calendars.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 24.dp).padding(bottom = 8.dp),
            )
        }
        Seasons.sekki.forEach { sekki ->
            val accent = sekki.season.accent(dark)
            item(key = "sekki-${sekki.index}") {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(top = 20.dp, bottom = 6.dp, start = 24.dp, end = 24.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(Modifier.width(4.dp).height(36.dp).background(accent))
                    Spacer(Modifier.width(12.dp))
                    Column {
                        Text("${sekki.kanji}  ${sekki.romaji}", fontWeight = FontWeight.SemiBold, color = accent)
                        Text(
                            "${sekki.english}  ·  from ${cycle.startOf(sekki.index * 3).format(shortDate)}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
            items(Seasons.ko.subList(sekki.index * 3, sekki.index * 3 + 3), key = { "ko-${it.index}" }) { ko ->
                val isCurrent = ko.index == currentIndex
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clickable { onOpen(ko.index) }
                        .background(if (isCurrent) MaterialTheme.colorScheme.secondaryContainer else Color.Transparent)
                        .padding(horizontal = 24.dp, vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        ko.number.toString(),
                        modifier = Modifier.width(32.dp),
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Image(
                        painter = painterResource(Paintings.ids[ko.index]),
                        contentDescription = null,
                        modifier = Modifier
                            .size(48.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(Color(0xFFF5F0E6)),
                        contentScale = ContentScale.Crop,
                    )
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(ko.kanji, fontFamily = FontFamily.Serif, fontSize = 18.sp)
                        Text(ko.english, style = MaterialTheme.typography.bodyMedium)
                    }
                    Text(
                        if (isCurrent) "Now" else cycle.startOf(ko.index).format(shortDate),
                        style = MaterialTheme.typography.bodySmall,
                        color = if (isCurrent) accent else MaterialTheme.colorScheme.onSurfaceVariant,
                        fontWeight = if (isCurrent) FontWeight.SemiBold else FontWeight.Normal,
                    )
                }
            }
        }
        item { Spacer(Modifier.height(24.dp)) }
    }
}
