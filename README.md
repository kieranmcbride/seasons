# Seasons 季節

An Android app for Japan's 72 microseasons (七十二候, shichijūni kō) and 24 solar terms (二十四節気).

- **Opening:** 季節 ("seasons") fades in like ink on paper, then dissolves into today's season.
- **Today** (今): today's microseason, with its names, a watercolor painting, its dates, and which day of it you're on. It always shows the current day.
- **Calendar** (暦): all 72 seasons grouped under the 24 terms, with this year's start dates and a thumbnail of each painting. Tap one to open it.

Dates are calculated from the sun's position (each kō = 5° of solar longitude, starting at 315° for Risshun), so they stay correct every year. They can differ by a day from printed calendars.

## Install on your phone

1. Install **Android Studio** (free): https://developer.android.com/studio
2. Unzip this folder and choose **File → Open**, then pick the `Microseasons` folder. Let it finish syncing; the first sync downloads Gradle and the Android libraries.
   - If it offers to upgrade the Android Gradle Plugin, accepting is fine.
3. On your phone, turn on **Developer options** (Settings → About phone → tap *Build number* 7 times), then turn on **USB debugging** (or **Wireless debugging**).
4. Connect the phone, choose it in the device dropdown at the top of Android Studio, and press **Run ▶**. The app stays installed after you unplug.

### Or build an APK file to sideload
**Build → Build App Bundle(s) / APK(s) → Build APK(s)**. The file appears at
`app/build/outputs/apk/debug/app-debug.apk`. Copy it to the phone and open it.

## Project layout

```
app/src/main/java/app/microseasons/
  Seasons.kt         the 24 sekki and 72 kō (kanji, reading, English)
  SolarCalendar.kt   sun-position math and date ranges
  Paintings.kt       the 72 painting images, in order
  MainActivity.kt    tabs, and keeping "today" current
  ui/Launch.kt       the 季節 opening
  ui/Screens.kt      Today / season view and the Calendar list
  ui/Theme.kt        colours (light and dark), one accent per season
app/src/main/res/drawable-nodpi/ko_01.webp … ko_72.webp   the paintings
tools/paintings/     the code that draws the paintings (see its README)
```

Kotlin, Jetpack Compose, Material 3. minSdk 26 (Android 8.0).
