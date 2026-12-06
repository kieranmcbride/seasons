package app.microseasons

import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import kotlin.math.floor
import kotlin.math.sin

/**
 * Works out the microseasons from the sun's position, so dates are right for any year
 * rather than hard-coded.
 *
 * Each kō spans 5° of the sun's ecliptic longitude; kō 1 (Risshun) begins at 315°.
 * A day belongs to the kō in effect at the end of that day in Japan time, which is how
 * Japanese calendars assign the start day of each term.
 */
object SolarCalendar {

    private val JAPAN = ZoneOffset.ofHours(9)

    /** Sun's apparent ecliptic longitude in degrees (low-precision formula, ~0.01° accuracy). */
    fun sunLongitude(instant: Instant): Double {
        val julianDay = instant.epochSecond / 86400.0 + 2440587.5
        val n = julianDay - 2451545.0
        val meanLongitude = 280.460 + 0.9856474 * n
        val meanAnomaly = Math.toRadians(357.528 + 0.9856003 * n)
        val lambda = meanLongitude + 1.915 * sin(meanAnomaly) + 0.020 * sin(2 * meanAnomaly)
        return ((lambda % 360) + 360) % 360
    }

    /** Index 0..71 of the kō for a calendar date. */
    fun koIndexOn(date: LocalDate): Int {
        val endOfDay = date.plusDays(1).atStartOfDay(JAPAN).toInstant().minusSeconds(1)
        val sinceRisshun = (sunLongitude(endOfDay) - 315.0 + 360.0) % 360.0
        return floor(sinceRisshun / 5.0).toInt().coerceIn(0, 71)
    }

    /**
     * One full cycle of 72 kō, Risshun to Risshun.
     * [starts] has 73 dates: the start of each kō, plus the start of the next cycle.
     */
    class Cycle(val starts: List<LocalDate>) {
        fun startOf(index: Int): LocalDate = starts[index]
        fun lastDayOf(index: Int): LocalDate = starts[index + 1].minusDays(1)
        fun lengthOf(index: Int): Int = (starts[index + 1].toEpochDay() - starts[index].toEpochDay()).toInt()
    }

    /** The cycle that contains [date]. */
    fun cycleContaining(date: LocalDate): Cycle {
        // Step back to the first day of Risshun.
        var start = date
        while (!(koIndexOn(start) == 0 && koIndexOn(start.minusDays(1)) != 0)) {
            start = start.minusDays(1)
        }
        val starts = mutableListOf(start)
        var day = start.plusDays(1)
        while (starts.size < 73) {
            val expected = starts.size % 72
            if (koIndexOn(day) == expected) starts.add(day)
            day = day.plusDays(1)
        }
        return Cycle(starts)
    }
}
