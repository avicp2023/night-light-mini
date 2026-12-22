# Night Light Mini

A small, offline desktop utility that adds a warm amber tint to the screen, with manual controls, a weekly schedule and a system-tray icon.

## בעברית

### מה התוכנה עושה?

Night Light Mini מציגה שכבת צבע חמה ועדינה מעל שולחן העבודה. אפשר להפעיל ולכבות אותה ידנית, לשנות את העוצמה ולהגדיר שעות וימים להפעלה אוטומטית.

- הפעלה וכיבוי מיידיים של מסנן הגוון.
- בחירת עוצמת הגוון החם.
- תזמון לפי ימים ושעות, כולל טווח שחוצה את חצות.
- אייקון במגש המערכת עם תפריט להפעלה, לכיבוי ולפתיחת ההגדרות.
- סגירת החלון ממזערת את התוכנה למגש המערכת.
- לחיצה נוספת על קיצור הדרך פותחת את החלון הקיים גם כאשר התוכנה כבר פועלת ברקע.
- הפעלה אוטומטית עם הכניסה למחשב וקיצור דרך בשולחן העבודה.
- חלון גדול וניתן לשינוי גודל, עם כפתור הגדלה ואזור הגדרות שניתן לגלול.
- שינוי שעות באמצעות כפתורי + ו־− או הקלדה ישירה בפורמט 24 שעות (HH:mm).
- בחירת עוצמה מעדכנת גם את אחוז העוצמה בשורת המצב העליונה.
- בתפריט היישומים מופיעה אפשרות הסרה נפרדת, ובסביבות שולחן עבודה שתומכות בכך גם פעולת הסרה בלחיצה ימנית על סמל התוכנה.
- מסיר ההתקנה מוחק גם קיצור דרך אישי בשולחן העבודה והפעלה אוטומטית. ההגדרות האישיות נשמרות.
- ההגדרות נשמרות במחשב. אין חשבון, שרת, פרסומות או צורך בחיבור לאינטרנט.

### התקנה ב-Linux Mint

הורידו את night-light-mini_0.4.1-1_amd64.deb מעמוד Releases, לחצו עליו לחיצה כפולה והתקינו דרך מנהל התוכנות.

אפשר להתקין גם דרך המסוף מתוך תיקיית ההורדה:

~~~bash
sudo apt install ./night-light-mini_0.4.1-1_amd64.deb
~~~

להסרה דרך התפריט חפשו "הסר את Night Light Mini". בקיצור הדרך הראשי, לחיצה ימנית עשויה להציג גם פעולת הסרה בהתאם לתמיכת תפריט שולחן העבודה.

אפשר להסיר דרך המסוף בכל עת:

~~~bash
sudo apt purge night-light-mini
~~~

הסרה זו מסירה את קובצי התוכנה ואת קיצורי הדרך המערכתיים. אם נוצר בעבר קיצור דרך אישי או הוגדרה הפעלה אוטומטית, אפשר לנקות אותם בפקודות:

~~~bash
rm -f "$HOME/.config/autostart/night-light-mini.desktop"
rm -f "$HOME/.local/share/applications/night-light-mini.desktop"
rm -f "$HOME/.local/share/applications/night-light-mini-uninstall.desktop"
DESKTOP_DIR="$(xdg-user-dir DESKTOP 2>/dev/null || printf '%s/Desktop' "$HOME")"
rm -f "$DESKTOP_DIR/night-light-mini.desktop" "$HOME/Desktop/night-light-mini.desktop"
~~~

ההגדרות נשמרות כדי שניתן יהיה להתקין מחדש בלי להגדיר הכול שוב.

### תאימות Linux

חבילת ה-DEB מיועדת למחשבי 64-bit מסוג x86-64 ולהפצות מבוססות Debian/Ubuntu המשתמשות ב-APT, ובפרט:

- Linux Mint 21.x ו-22.x.
- Ubuntu 22.04 LTS ו-24.04 LTS.
- הפצות Debian-based עם glibc 2.35 ומעלה וחבילות התלויות הנדרשות.

נדרשת סביבת X11 (Xorg); Wayland אינו נתמך בגרסה זו. החבילה אינה מיועדת להתקנה ישירה ב-Fedora, openSUSE או Arch Linux. עבורן נדרשת חבילה ייעודית אחרת, כגון RPM או PKGBUILD.

### קובץ הפעלה נייד

אפשר להוריד גם את NightLightMini מעמוד Releases ולהפעילו ללא התקנה:

~~~bash
chmod +x NightLightMini
./NightLightMini
~~~

### Windows 10/11

הורידו את NightLightMini.exe מעמוד Releases והפעילו בלחיצה כפולה. בגרסה זו קובץ Windows הוא קובץ נייד, ללא מתקין ייעודי.

## English

Night Light Mini is a small, offline desktop utility that places a warm amber overlay over the desktop. It offers manual on/off control, adjustable intensity, a weekly schedule, a system-tray menu, desktop shortcuts and optional automatic startup. Launching it again brings the existing window to the foreground.

Version 0.4.1 adds an uninstall action to desktop launchers where supported, plus a separate uninstall entry in the applications menu. The uninstaller removes the package and per-user launchers/autostart entry while preserving preferences.

### Linux installation

Download night-light-mini_0.4.1-1_amd64.deb on Linux Mint 21.x/22.x or Ubuntu 22.04/24.04 (64-bit x86-64), double-click it and install with the graphical package manager.

To remove it, choose "הסר את Night Light Mini" from the applications menu, or run:

~~~bash
sudo apt purge night-light-mini
~~~

The package requires an X11 (Xorg) session. Wayland, Fedora, openSUSE and Arch Linux are not supported by this DEB package.

### Portable Linux build

Download NightLightMini from Releases and run:

~~~bash
chmod +x NightLightMini
./NightLightMini
~~~

### Windows

Download NightLightMini.exe from Releases and run it. It is a portable executable; a Windows installer is not included in this version.
