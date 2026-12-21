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
- בתפריט היישומים מופיעה גם אפשרות נפרדת להסרת התוכנה.
- ההגדרות נשמרות במחשב. אין חשבון, שרת, פרסומות או צורך בחיבור לאינטרנט.

### התקנה ב-Linux Mint

החל מגרסה 0.04 זמינה חבילת Debian להתקנה רגילה:

1. הורידו את night-light-mini_0.4.0-1_amd64.deb מעמוד Releases.
2. לחצו לחיצה כפולה על קובץ ה-DEB.
3. מנהל התוכנות ייפתח. לחצו על התקנה ואשרו את הסיסמה.
4. לאחר ההתקנה חפשו בתפריט היישומים Night Light Mini או תאורת לילה.

אפשר להתקין גם דרך המסוף מתוך תיקיית ההורדה:

~~~bash
sudo apt install ./night-light-mini_0.4.0-1_amd64.deb
~~~

כדי להסיר, חפשו בתפריט היישומים את "הסרת Night Light Mini" ואשרו את הפעולה. לחלופין:

~~~bash
sudo apt remove night-light-mini
~~~

אם החלון נסגר והתוכנה נשארת במגש המערכת, לחיצה נוספת על Night Light Mini בתפריט היישומים תציג את החלון הקיים ולא תפעיל עותק נוסף.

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

Night Light Mini is a small, offline desktop utility that places a warm amber overlay over the desktop. It offers instant on/off control, adjustable intensity, a weekly schedule, a system-tray menu, desktop shortcuts and optional automatic startup. Launching it again brings the existing window to the foreground. The Linux Mint package also adds a separate uninstall entry to the applications menu.

### Linux installation

Version 0.04 includes a Debian package for 64-bit x86-64 systems. On Linux Mint 21.x/22.x and Ubuntu 22.04/24.04, download night-light-mini_0.4.0-1_amd64.deb, double-click it and install with the graphical package manager. The applications menu includes both Night Light Mini and a separate Uninstall Night Light Mini entry.

The package requires an X11 (Xorg) session. Wayland, Fedora, openSUSE and Arch Linux are not supported by this DEB package.

### Portable Linux build

Download NightLightMini from Releases and run:

~~~bash
chmod +x NightLightMini
./NightLightMini
~~~

### Windows

Download NightLightMini.exe from Releases and run it. It is a portable executable; a Windows installer is not included in this version.

## Build the Debian package from source

After building dist/NightLightMini with PyInstaller, run:

~~~bash
bash packaging/linux/build-deb.sh 0.4.0-1
~~~

The resulting package is placed in dist/night-light-mini_0.4.0-1_amd64.deb.
