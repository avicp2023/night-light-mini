"""Main Hebrew settings window and system-tray integration."""
from __future__ import annotations

import logging
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QTime
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QPushButton, QSlider, QSystemTrayIcon,
    QTimeEdit, QVBoxLayout, QWidget, QMenu,
)

from .overlay import OverlayManager
from .scheduler import is_schedule_active
from .startup import create_desktop_shortcut, is_startup_enabled, set_startup_enabled

LOG = logging.getLogger(__name__)
DAYS = [("ב׳", 0), ("ג׳", 1), ("ד׳", 2), ("ה׳", 3), ("ו׳", 4), ("שבת", 5), ("א׳", 6)]


class NightLightWindow(QMainWindow):
    def __init__(self, overlay: OverlayManager, settings, start_in_background=False):
        super().__init__()
        self.overlay = overlay
        self.settings = settings
        self._closing_for_exit = False
        self.setWindowTitle("Night Light Mini")
        self.setWindowIcon(make_icon(False))
        self.setFixedSize(420, 590)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build_ui()
        self._build_tray()
        self._load_settings()

        self.schedule_timer = QTimer(self)
        self.schedule_timer.setInterval(20_000)
        self.schedule_timer.timeout.connect(self._apply_schedule)
        self.schedule_timer.start()
        self._apply_schedule(initial=True)
        if not start_in_background or not self.tray.isVisible():
            self.show()

    def _build_ui(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background:#f4f7fb; color:#1e293b; font-family:'Segoe UI','Noto Sans Hebrew',sans-serif; font-size:10pt; }
            QGroupBox { background:white; border:1px solid #dce4ee; border-radius:12px; margin-top:12px; padding:12px; font-weight:600; }
            QGroupBox::title { subcontrol-origin:margin; right:14px; padding:0 5px; color:#334155; }
            QLabel#muted { color:#64748b; font-size:9pt; }
            QLabel#status { background:#e8eef5; color:#475569; border-radius:10px; padding:8px 12px; font-weight:600; }
            QPushButton { background:#e8eef5; color:#243447; border:0; border-radius:9px; padding:9px 12px; font-weight:600; }
            QPushButton:hover { background:#dbe6f2; }
            QPushButton#toggle { background:#2563a6; color:white; font-size:12pt; padding:13px; }
            QPushButton#toggle:checked { background:#b7791f; }
            QSlider::groove:horizontal { height:6px; background:#dbe4ee; border-radius:3px; }
            QSlider::sub-page:horizontal { background:#d69b43; border-radius:3px; }
            QSlider::handle:horizontal { background:white; border:2px solid #c58a34; width:16px; margin:-6px 0; border-radius:8px; }
            QTimeEdit { background:#f8fafc; border:1px solid #d8e1eb; border-radius:7px; padding:6px; min-width:82px; }
        """)

        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(10)

        header = QHBoxLayout()
        logo = QLabel("☾")
        logo.setStyleSheet("font-size:28pt; color:#c58a34; background:#fff4df; border-radius:14px; padding:1px 13px;")
        title_box = QVBoxLayout()
        title = QLabel("Night Light Mini")
        title.setStyleSheet("font-size:17pt; font-weight:700; color:#1e3552;")
        subtitle = QLabel("מסנן גוון חם למסך המחשב")
        subtitle.setObjectName("muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addWidget(logo)
        header.addSpacing(8)
        header.addLayout(title_box)
        header.addStretch(1)
        root.addLayout(header)

        self.status_label = QLabel("המסנן כבוי")
        self.status_label.setObjectName("status")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.status_label)

        self.toggle_button = QPushButton("הפעלת מסנן תאורת לילה")
        self.toggle_button.setObjectName("toggle")
        self.toggle_button.setCheckable(True)
        self.toggle_button.clicked.connect(self._manual_toggle)
        root.addWidget(self.toggle_button)

        strength = QGroupBox("עוצמת הגוון החם")
        strength_layout = QVBoxLayout(strength)
        strength_header = QHBoxLayout()
        strength_header.addWidget(QLabel("חלשה"))
        strength_header.addStretch(1)
        self.strength_value = QLabel("55%")
        self.strength_value.setStyleSheet("font-weight:700; color:#a66d1d;")
        strength_header.addWidget(self.strength_value)
        strength_header.addStretch(1)
        strength_header.addWidget(QLabel("חזקה"))
        self.strength_slider = QSlider(Qt.Orientation.Horizontal)
        self.strength_slider.setRange(10, 100)
        self.strength_slider.setValue(55)
        self.strength_slider.valueChanged.connect(self._strength_changed)
        strength_layout.addLayout(strength_header)
        strength_layout.addWidget(self.strength_slider)
        root.addWidget(strength)

        schedule = QGroupBox("תזמון אוטומטי")
        schedule_layout = QVBoxLayout(schedule)
        self.schedule_enabled = QCheckBox("הפעל לפי שעות וימים קבועים")
        self.schedule_enabled.toggled.connect(self._save_and_apply_schedule)
        schedule_layout.addWidget(self.schedule_enabled)
        times = QGridLayout()
        times.addWidget(QLabel("שעת הפעלה"), 0, 0)
        self.start_time = QTimeEdit(QTime(20, 0))
        self.start_time.setDisplayFormat("HH:mm")
        self.start_time.timeChanged.connect(self._save_and_apply_schedule)
        times.addWidget(self.start_time, 0, 1)
        times.addWidget(QLabel("שעת כיבוי"), 0, 2)
        self.end_time = QTimeEdit(QTime(7, 0))
        self.end_time.setDisplayFormat("HH:mm")
        self.end_time.timeChanged.connect(self._save_and_apply_schedule)
        times.addWidget(self.end_time, 0, 3)
        schedule_layout.addLayout(times)
        days_label = QLabel("ימי תחילת התזמון:")
        days_label.setObjectName("muted")
        schedule_layout.addWidget(days_label)
        days_row = QHBoxLayout()
        self.day_checks = {}
        for label, day in DAYS:
            check = QCheckBox(label)
            check.setChecked(True)
            check.toggled.connect(self._save_and_apply_schedule)
            self.day_checks[day] = check
            days_row.addWidget(check)
        schedule_layout.addLayout(days_row)
        note = QLabel("בתזמון שחוצה את חצות, יום הבחירה הוא יום תחילת הפעולה.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        schedule_layout.addWidget(note)
        root.addWidget(schedule)

        options = QGroupBox("הפעלה ונוחות")
        options_layout = QVBoxLayout(options)
        self.startup_checkbox = QCheckBox("הפעל את התוכנה אוטומטית בכניסה למחשב")
        self.startup_checkbox.toggled.connect(self._startup_toggled)
        options_layout.addWidget(self.startup_checkbox)
        shortcut = QPushButton("צור קיצור דרך בשולחן העבודה")
        shortcut.clicked.connect(self._create_shortcut)
        options_layout.addWidget(shortcut)
        root.addWidget(options)

        footer = QLabel("סגירת החלון משאירה את התוכנה פועלת במגש המערכת.")
        footer.setObjectName("muted")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setWordWrap(True)
        root.addWidget(footer)
        self.setCentralWidget(central)

    def _build_tray(self):
        self.tray = QSystemTrayIcon(make_icon(False), self)
        self.tray.setToolTip("Night Light Mini")
        menu = QMenu()
        open_action = QAction("פתח הגדרות", self)
        open_action.triggered.connect(self.show_window)
        self.toggle_action = QAction("הפעל מסנן", self)
        self.toggle_action.triggered.connect(lambda: self._set_enabled(not self.overlay.enabled))
        exit_action = QAction("יציאה מהתוכנה", self)
        exit_action.triggered.connect(self.exit_app)
        menu.addAction(open_action)
        menu.addAction(self.toggle_action)
        menu.addSeparator()
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tray_activated)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()
        else:
            LOG.warning("System tray is not available; the application will stay in the taskbar.")

    def _load_settings(self):
        self.settings.beginGroup("general")
        saved_enabled = self.settings.value("enabled", False, type=bool)
        intensity = self.settings.value("intensity", 55, type=int)
        schedule_on = self.settings.value("schedule_enabled", False, type=bool)
        start = QTime.fromString(self.settings.value("start_time", "20:00"), "HH:mm")
        end = QTime.fromString(self.settings.value("end_time", "07:00"), "HH:mm")
        selected_days = self.settings.value("days", "0,1,2,3,4,5,6")
        self.settings.endGroup()
        self._saved_enabled = saved_enabled
        self.strength_slider.setValue(max(10, min(100, intensity)))
        self.schedule_enabled.setChecked(schedule_on)
        self.start_time.setTime(start if start.isValid() else QTime(20, 0))
        self.end_time.setTime(end if end.isValid() else QTime(7, 0))
        try:
            days = {int(item) for item in str(selected_days).split(",") if item}
        except ValueError:
            days = set(range(7))
        for day, check in self.day_checks.items():
            check.setChecked(day in days)
        self.startup_checkbox.blockSignals(True)
        self.startup_checkbox.setChecked(is_startup_enabled())
        self.startup_checkbox.blockSignals(False)
        self.strength_value.setText(f"{self.strength_slider.value()}%")

    def _save_settings(self):
        self.settings.beginGroup("general")
        self.settings.setValue("enabled", self.overlay.enabled)
        self.settings.setValue("intensity", self.strength_slider.value())
        self.settings.setValue("schedule_enabled", self.schedule_enabled.isChecked())
        self.settings.setValue("start_time", self.start_time.time().toString("HH:mm"))
        self.settings.setValue("end_time", self.end_time.time().toString("HH:mm"))
        chosen = sorted(day for day, check in self.day_checks.items() if check.isChecked())
        self.settings.setValue("days", ",".join(map(str, chosen)))
        self.settings.endGroup()
        self.settings.sync()

    def _manual_toggle(self, checked):
        self._set_enabled(checked)

    def _set_enabled(self, enabled: bool):
        try:
            self.overlay.set_filter(enabled, self.strength_slider.value())
        except Exception as exc:
            self.overlay.disable()
            QMessageBox.warning(self, "לא ניתן להפעיל את המסנן", str(exc))
            enabled = False
        self._saved_enabled = bool(enabled)
        self._update_status()
        self._save_settings()

    def _strength_changed(self, value: int):
        self.strength_value.setText(f"{value}%")
        if self.overlay.enabled:
            try:
                self.overlay.set_filter(True, value)
            except Exception as exc:
                self.overlay.disable()
                QMessageBox.warning(self, "שגיאה בעדכון המסנן", str(exc))
        self._save_settings()

    def _selected_days(self):
        return {day for day, check in self.day_checks.items() if check.isChecked()}

    def _save_and_apply_schedule(self, *_args):
        self._save_settings()
        self._apply_schedule()

    def _apply_schedule(self, initial=False):
        if self.schedule_enabled.isChecked():
            active = is_schedule_active(
                datetime.now(), self.start_time.time().toPython(),
                self.end_time.time().toPython(), self._selected_days(),
            )
            if active != self.overlay.enabled:
                self._set_enabled(active)
        elif initial:
            self._set_enabled(self._saved_enabled)
        self._update_status()

    def _startup_toggled(self, enabled):
        try:
            set_startup_enabled(enabled)
            self._save_settings()
        except Exception as exc:
            self.startup_checkbox.blockSignals(True)
            self.startup_checkbox.setChecked(not enabled)
            self.startup_checkbox.blockSignals(False)
            QMessageBox.warning(self, "הגדרת הפעלה אוטומטית", f"לא ניתן לשנות את ההגדרה:\n{exc}")

    def _create_shortcut(self):
        try:
            path = create_desktop_shortcut()
            QMessageBox.information(self, "קיצור הדרך נוצר", f"קיצור הדרך נשמר כאן:\n{path}")
        except Exception as exc:
            QMessageBox.warning(self, "לא ניתן ליצור קיצור דרך", str(exc))

    def _update_status(self):
        active = self.overlay.enabled
        self.toggle_button.setChecked(active)
        if active:
            self.status_label.setText(f"מסנן פעיל · עוצמה {self.strength_slider.value()}%")
            self.status_label.setStyleSheet("background:#fff2d9; color:#905b12; border-radius:10px; padding:8px 12px; font-weight:600;")
            self.toggle_button.setText("כיבוי מסנן תאורת לילה")
            self.toggle_action.setText("כבה מסנן")
        else:
            self.status_label.setText("המסנן כבוי")
            self.status_label.setStyleSheet("")
            self.toggle_button.setText("הפעלת מסנן תאורת לילה")
            self.toggle_action.setText("הפעל מסנן")
        self.tray.setIcon(make_icon(active))
        self.tray.setToolTip("Night Light Mini – המסנן פעיל" if active else "Night Light Mini – המסנן כבוי")

    def show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            self.show_window()

    def closeEvent(self, event):  # noqa: N802 - Qt API name
        if self._closing_for_exit or not self.tray.isVisible():
            self.overlay.disable()
            event.accept()
            QApplication.quit()
        else:
            event.ignore()
            self.hide()
            self.tray.showMessage("Night Light Mini", "התוכנה ממשיכה לפעול ברקע.", QSystemTrayIcon.MessageIcon.Information, 2500)

    def exit_app(self):
        self._closing_for_exit = True
        self.schedule_timer.stop()
        self.overlay.close()
        self._save_settings()
        self.tray.hide()
        QApplication.quit()


def make_icon(active: bool) -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#d69b43" if active else "#64748b"))
    painter.drawEllipse(9, 9, 46, 46)
    painter.setBrush(QColor("#f4f7fb"))
    painter.drawEllipse(25, 1, 38, 38)
    painter.end()
    return QIcon(pixmap)
