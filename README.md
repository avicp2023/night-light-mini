# Night Light Mini

A small, offline desktop utility that adds a warm amber tint to the screen, with manual controls, a weekly schedule and a system-tray icon.

## בעברית

### מה התוכנה עושה?

Night Light Mini מציגה שכבת צבע חמה ועדינה מעל שולחן העבודה, כדי להפחית את תחושת האור הכחלחל במסך. אפשר להפעיל ולכבות אותה ידנית, לשנות את העוצמה ולהגדיר שעות וימים להפעלה אוטומטית.

- כפתור להפעלה ולכיבוי מיידיים.
- בחירת עוצמת הגוון החם.
- תזמון לפי ימים ושעות, כולל טווח שחוצה את חצות.
- אייקון במגש המערכת עם תפריט להפעלה, לכיבוי ולפתיחת ההגדרות.
- סגירת החלון ממזערת את התוכנה למגש המערכת; היציאה מתבצעת דרך תפריט האייקון.
- אפשרות להפעלה אוטומטית עם הכניסה למחשב וליצירת קיצור דרך בשולחן העבודה.
- חלון גדול וניתן לשינוי גודל באמצעות גרירת המסגרת, כפתור הגדלה/החזרה, ואזור הגדרות שניתן לגלול.
- תמיכה במספר מסכים.
- ההגדרות נשמרות במחשב. אין חשבון, שרת, פרסומות או צורך בחיבור לאינטרנט.

### מערכות נתמכות

- Windows 10 ו-Windows 11.
- Linux Mint Cinnamon בסביבת X11 (Xorg).

**חשוב:** הגרסה הראשונה ל-Linux דורשת הפעלה בסביבת X11 ולא Wayland. אם המסנן אינו מצליח להגדיר העברת לחיצות עכבר, הוא לא יופעל כדי שלא יחסום את השימוש במחשב.

### התקנה והפעלה

קבצים מוכנים יפורסמו בעמוד [Releases](https://github.com/avicp2023/night-light-mini/releases).

**Linux Mint:** הורידו את NightLightMini מעמוד Releases, פתחו מסוף בתיקיית ההורדה והפעילו:

~~~bash
chmod +x NightLightMini
./NightLightMini
~~~

**Windows:** הורידו את NightLightMini.exe מעמוד Releases והפעילו בלחיצה כפולה.

### הפעלה מקוד המקור

נדרשת Python 3.10 ומעלה. מומלץ להשתמש בסביבה וירטואלית:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
~~~

### מגבלות ידועות

- שכבת הצבע היא מסנן חזותי שמצויר מעל שולחן העבודה; היא אינה משנה את הגדרות הכיול או את חומרת המסך.
- יישומים מסוימים במסך מלא בלעדי, מסכים מאובטחים או תוכן מוגן עשויים להופיע מעל השכבה או לעקוף אותה.
- Linux Wayland אינו נתמך בגרסה זו.
- מסנן גוון חם אינו טיפול רפואי ואינו מבטיח מניעת עייפות עיניים.

## English

Night Light Mini is a small, offline desktop utility that places a warm amber overlay over the desktop. It offers instant on/off control, adjustable intensity, a weekly schedule, a system-tray menu, desktop shortcuts and optional automatic startup.

The settings window opens at a larger size, can be resized by dragging its edges, includes a maximize/restore button, and keeps all settings accessible in a scrollable area.

### Supported systems

- Windows 10 and Windows 11.
- Linux Mint Cinnamon under X11 (Xorg). Wayland is not supported in this version.

### Run from source

Python 3.10 or newer is required:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
~~~

On Windows, activate the virtual environment with .venv/Scripts/activate and run python main.py.

### Notes

The overlay is a visual tint, not a hardware display calibration tool. Some exclusive full-screen applications, secure desktops and protected video may bypass it. The program works locally and does not need an internet connection.
