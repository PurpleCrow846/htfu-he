/*
 * Copyright (C) 2026 PurpleCrow846
 *
 * HTFU is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.
 *
 * HTFU is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License along with HTFU. If not, see the LICENSE file.
 */
package app.htfu;

import android.content.Context;
import android.content.SharedPreferences;
import android.webkit.JavascriptInterface;
import java.util.HashMap;

/** Hebrew fork: language for native text (toasts, notifications, widget). Hebrew unless the page chose English.
 *  The page sets it through the AndroidLang bridge; it is kept in prefs "htfu-lang" so receivers see it too. */
final class Lang {
    private static String lang = null;
    private static final HashMap<String, String> HE = new HashMap<>();
    static {
        String[] p = {
            "OK", "אישור", "Cancel", "ביטול",
            "Workout day", "יום אימון", "Rest day", "יום מנוחה", "Streak ", "רצף ", "Start workout", "התחלת אימון", "Open HTFU", "פתיחת HTFU",
            "Workout in progress", "אימון בתהליך", "Current set and rest countdown on the lock screen, with Set done and Skip rest buttons", "הסט הנוכחי וספירת המנוחה במסך הנעילה, עם כפתורי סיום סט ודילוג על מנוחה",
            "Set logged", "הסט נרשם", "Open HTFU for your next set.", "פתחו את HTFU לסט הבא.", "Rest · next: ", "מנוחה · הבא: ",
            "Could not share.", "השיתוף נכשל.", "Could not share the picture.", "שיתוף התמונה נכשל.", "Could not export the log.", "ייצוא היומן נכשל.", "Could not create backup.", "יצירת הגיבוי נכשלה.",
            "Can't open that link.", "אי אפשר לפתוח את הקישור.", "No browser found to open the link.", "לא נמצא דפדפן לפתיחת הקישור.",
            "HTFU could not open.", "HTFU לא הצליחה להיפתח.", "Share an HTFU file.", "שתפו קובץ של HTFU.", "File is over 2 MB. Use a smaller backup.", "הקובץ גדול מ-2MB. השתמשו בגיבוי קטן יותר.",
            "Already imported.", "כבר יובא.", "Could not read that file.", "לא הצלחנו לקרוא את הקובץ.", "Backup cancelled.", "הגיבוי בוטל.", "Backup data missing.", "נתוני הגיבוי חסרים.",
            "Backup saved.", "הגיבוי נשמר.", "Could not save backup.", "שמירת הגיבוי נכשלה.", "Exact alarms are already allowed for HTFU.", "שעונים מדויקים כבר מותרים ל-HTFU.",
            "Open \"Alarms & reminders\" and allow it for HTFU.", "פתחו את \"שעונים מעוררים ותזכורות\" ואשרו ל-HTFU.", "Open Settings > Apps > HTFU > Alarms & reminders and allow it.", "פתחו הגדרות > אפליקציות > HTFU > שעונים מעוררים ותזכורות ואשרו.",
            "No app found to choose a photo.", "לא נמצאה אפליקציה לבחירת תמונה.", "No camera app found. Use Choose photo instead.", "לא נמצאה אפליקציית מצלמה. השתמשו ב\"בחירת תמונה\".",
            "The camera could not be opened. Use Choose photo instead.", "לא הצלחנו לפתוח את המצלמה. השתמשו ב\"בחירת תמונה\".", "The camera did not return a photo.", "המצלמה לא החזירה תמונה.",
            "Rest countdown", "ספירת מנוחה", "Shows the time left in your rest between sets", "מציג את זמן המנוחה שנשאר בין סטים", "Rest over", "המנוחה הסתיימה",
            "Tells you when the rest is over and the next set is up", "מודיע כשהמנוחה הסתיימה והסט הבא מחכה", "Time for your next set.", "הגיע הזמן לסט הבא.", "Up next: ", "הבא בתור: ",
            "Workout reminders", "תזכורות אימון", "Reminds you on the days you set in HTFU", "מזכיר לכם בימים שקבעתם ב-HTFU", "Workout day. Your session is waiting.", "יום אימון. האימון שלכם מחכה.", "HTFU Workouts", "HTFU אימונים", "HTFU Nutrition", "HTFU תזונה", "Nutrition · Today", "תזונה · היום", "No food logged today", "לא נרשם מזון היום", "No food logged yet", "עדיין לא נרשם מזון", "kcal eaten today", "קק״ל נאכלו היום", "kcal left of", "קק״ל נותרו מתוך", "kcal over", "קק״ל מעל", "Protein", "חלבון", "Fat", "שומן", "Carbs", "פחמימות", "Calories from protein", "קלוריות מחלבון", "No app found to choose a file.", "לא נמצאה אפליקציה לבחירת קובץ.", "Choose the Strong CSV", "בחירת קובץ CSV של Strong", "Add food", "הוספת מזון", "Scan barcode", "סריקת ברקוד", "g", "ג׳", "fat", "שומן", "carbs", "פחמימות", "kcal", "קק״ל"
        };
        for (int i = 0; i + 1 < p.length; i += 2) HE.put(p[i], p[i + 1]);
    }

    static void init(Context c) {
        if (c == null) return;
        try { lang = c.getApplicationContext().getSharedPreferences("htfu-lang", 0).getString("lang", "he"); } catch (Throwable t) { lang = "he"; }
    }

    static boolean he() { return !"en".equals(lang); }

    static String t(String en) {
        if (!he()) return en;
        String h = HE.get(en);
        return h != null ? h : en;
    }

    /** window.AndroidLang.setLang("he" | "en") from the page. */
    static final class Bridge {
        private final Context ctx;
        Bridge(Context c) { ctx = c.getApplicationContext(); }
        @JavascriptInterface
        public void setLang(String l) {
            lang = "en".equals(l) ? "en" : "he";
            SharedPreferences.Editor e = ctx.getSharedPreferences("htfu-lang", 0).edit();
            e.putString("lang", lang).apply();
            try { TodayWidget.updateAll(ctx); } catch (Throwable ignored) { }
        }
        @JavascriptInterface
        public String getLang() { return lang == null ? "he" : lang; }
    }
}
