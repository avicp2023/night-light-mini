import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from night_light_mini.window import NightLightWindow


class FakeOverlay:
    def __init__(self):
        self.enabled = False
        self.intensity = 55

    def set_filter(self, enabled, intensity):
        self.enabled = bool(enabled)
        self.intensity = int(intensity)

    def disable(self):
        self.enabled = False

    def close(self):
        self.disable()


def test_changing_intensity_refreshes_top_status(tmp_path):
    app = QApplication.instance() or QApplication([])
    overlay = FakeOverlay()
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    window = NightLightWindow(overlay, settings)

    window._set_enabled(True)
    window.strength_slider.setValue(78)

    assert window.strength_value.text() == "78%"
    assert "עוצמה 78%" in window.status_label.text()
    assert overlay.intensity == 78

    window.schedule_timer.stop()
    window.tray.hide()
    window.hide()
    window.deleteLater()
    overlay.close()
    app.processEvents()
