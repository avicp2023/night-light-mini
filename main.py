"""Application entry point for Night Light Mini."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from PySide6.QtCore import QLockFile, QSettings, QStandardPaths
from PySide6.QtWidgets import QApplication, QMessageBox

from night_light_mini.overlay import OverlayManager
from night_light_mini.window import NightLightWindow


def main() -> int:
    parser = argparse.ArgumentParser(description="Night Light Mini")
    parser.add_argument("--background", action="store_true", help="Start minimized to the system tray")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stderr)],
    )

    app = QApplication(sys.argv[:1])
    app.setApplicationName("NightLightMini")
    app.setOrganizationName("AvrahamProjects")
    app.setApplicationVersion("0.1.0")
    app.setQuitOnLastWindowClosed(False)

    data_dir = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    data_dir.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(data_dir / "night-light-mini.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        QMessageBox.information(None, "Night Light Mini", "התוכנה כבר פועלת. אפשר לפתוח אותה דרך הסמל במגש המערכת.")
        return 0

    settings = QSettings("AvrahamProjects", "NightLightMini")
    overlay = OverlayManager()
    window = NightLightWindow(overlay, settings, start_in_background=args.background)
    app.aboutToQuit.connect(overlay.close)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
