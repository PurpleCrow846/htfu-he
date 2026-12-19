> **HTFU עברית — a Hebrew fork of [HTFU](https://github.com/PurpleCrow846/htfu) by PurpleCrow846, based on HTFU 1.21 (December 2026). Licensed GPL-3.0 like HTFU.**
> Modifications in this fork:
> - Hebrew is the main language (right-to-left layout, Hebrew text for all screens, the tour, dialogs, notifications, the widget, achievements and the share picture); English can be chosen in Settings. French is not included.
> - Its own app id `app.htfu.he` (installs beside HTFU), label "HTFU עברית", version 1.01, its own export authority and intent actions, and Hebrew voice cues (he-IL text-to-speech).
> - Food list: Israeli products (sold in Israel or with a 729 barcode, Hebrew names first) from Open Food Facts plus US products scanned by 10+ people, and generic foods from Tzameret (Israel Ministry of Health) instead of the Canadian Nutrient File. Search works in Hebrew and English.
> - Metric by default on a new install (kg, cm, km; Stronglifts starts on a 20 kg bar with 2.5 kg steps). Imperial is one tap away in Settings, and data or backups from HTFU keep the units they had.
> - Backups are compatible both ways with HTFU.
> - Same four permissions, no internet, GPL-3.0.

# HTFU

HTFU is an offline workout tracker for Android. Pick a program (Stronglifts 5x5, 100 Pushups, Couch to 5K, 5/3/1, military and first-responder fitness tests, and many more) or build your own, log every set, and watch your numbers go up.

- **No internet permission.** The app cannot go online. There are no ads, no analytics, no trackers and no account.
- **Your data stays on your phone.** Workouts, settings and progress photos live in the app's own storage. Android cloud backup and device-to-device transfer are switched off for it; the in-app backup file is the only way data leaves the phone, and only when you save it.
- **No third-party libraries.** Only the Android framework is used.

## Features

- More than 40 built-in programs: bodyweight (100 Pushups, 20 Pullups, 100 Squats, Recommended Routine, Murph), barbell (Stronglifts 5x5, Starting Strength, 5/3/1, nSuns, GZCLP, Greyskull LP, Texas Method, Madcow 5x5, Push Pull Legs, Upper Lower, YOLO), kettlebell (Simple & Sinister), running (Couch to 5K, Bridge to 10K, Half Marathon Novice 1, Beep Test), fitness tests (Army AFT, Marine PFT, Navy PRT, Air Force PFRA, CF EXPRES, Ontario PREP and PIN, firefighter tests) and mobility routines
- Custom plans with any mix of reps, weight, time and distance
- Automatic progression and deloads, a rest timer that keeps running in a notification, and optional voice cues
- Hands-free rep counter using the proximity or motion sensor
- Plate calculator and % of 1RM calculator, exercise how-to guides
- Charts, personal bests, streaks, a calendar and achievements
- Body weight, measurements and optional progress photos
- Nutrition: a food log by meal with an offline food list (Israeli products first in this fork) and an offline barcode reader, your own foods, calorie and macro targets from your profile and goal, and daily, weekly and macro charts
- Workout-day reminders (re-armed after a reboot) and home-screen widgets (HTFU Workouts and HTFU Nutrition)
- Backup and restore to a single file; Excel and CSV export; share plans and sessions with friends as files
- Imperial or metric units, six themes and a high-contrast colour scheme

## Permissions

| Permission | Why |
|---|---|
| `VIBRATE` | Rest timer and rep feedback |
| `POST_NOTIFICATIONS` | Workout reminders and the rest-timer notification |
| `RECEIVE_BOOT_COMPLETED` | Re-arm reminders after the phone restarts |
| `SCHEDULE_EXACT_ALARM` | Reminders and the rest timer go off on time |

That is the complete list. There is no `INTERNET` permission.

## How it is built

The app is a single offline web page (`app/src/main/assets/www/index.html`) shown in an Android `WebView`, plus a small Java layer (`app/src/main/java/app/htfu/`) for the things a web page cannot do: notifications, exact alarms, the boot receiver, the home-screen widget, vibration, the motion/proximity rep counter, text-to-speech cues, and saving/opening files through Android's file picker. The page talks to Java through `@JavascriptInterface` bridges (`AndroidExport`, `AndroidReminders`, `AndroidRest`, `AndroidVoice`, `AndroidLinks`). Links to outside sources open in your browser; the app itself never loads anything from the network.

The same page also runs as a web app at <https://htfu.app/>.

## Building

Requirements: JDK 17 and the Android SDK (platform 34, build-tools 34.0.0).

```sh
git clone https://github.com/PurpleCrow846/htfu-he.git
cd htfu-he
echo "sdk.dir=/path/to/Android/Sdk" > local.properties   # or set ANDROID_HOME
./gradlew assembleRelease
```

The unsigned APK is written to `app/build/outputs/apk/release/HTFU-he-1.01.apk`. Sign it with your own key:

```sh
apksigner sign --ks my.jks --out HTFU-he-1.01-signed.apk app/build/outputs/apk/release/HTFU-he-1.01.apk
```

`./gradlew assembleDebug` builds a debug-signed `HTFU-he-1.01-debug.apk` you can install directly.

## Food data

The Nutrition tab works fully offline. Its food list is built into the page and the barcode is read from a photo on the phone (the camera app takes the photo; HTFU has no camera permission). Barcode photos are not saved.

- **Open Food Facts** (<https://world.openfoodfacts.org/>): packaged foods. Contains information from Open Food Facts, made available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/); individual contents under the [Database Contents License](https://opendatacommons.org/licenses/dbcl/1-0/). The Hebrew fork uses the 5 December 2026 export, reduced to name (Hebrew and English), brand, barcode, calories, protein, fat, carbohydrate, sugars and serving size for products tagged as sold in Israel or with a 729 barcode, plus US products scanned by at least ten people. The reduced list is a derivative database shared under the same ODbL terms (the `foodcat110` block inside `index.html`).
- **Tzameret** (צמרת, Israel Ministry of Health, via data.gov.il, <https://data.gov.il/dataset/nutrition-database>): generic and whole foods and their household measures. Used under the data.gov.il open data licence, which allows copying, distribution, derivative works and commercial use with credit to the source. Source: Israel Ministry of Health, Tzameret national nutrition database.
- The food list can be rebuilt with `tools/refresh_food_he.sh` (Open Food Facts exports and the data.gov.il datastore API).

Food values are a guide; labels vary and Open Food Facts is filled in by volunteers, so some barcodes are missing.

## License

Copyright (C) 2026 PurpleCrow846

HTFU is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. See [LICENSE](LICENSE).

The page embeds subsets of these fonts, each under the SIL Open Font License 1.1 (texts in [`licenses/fonts/`](licenses/fonts/)): Oswald, Black Ops One, Bebas Neue, Archivo Black, Space Grotesk, Chakra Petch and Roboto Condensed.
