"""Application entry point for Night Light Mini."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from PySide6.QtCore import QLockFile, QSettings, QStandardPaths
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QMessageBox

from night_light_mini.overlay import OverlayManager
from night_light_mini.window import NightLightWindow

SINGLE_INSTANCE_SERVER = "NightLightMini_AvrahamProjects"


def _notify_running_instance(message: bytes) -> bool:
    """Ask an already-running copy to show its settings window."""
    socket = QLocalSocket()
    socket.connectToServer(SINGLE_INSTANCE_SERVER)
    if not socket.waitForConnected(500):
        return False
    socket.write(message)
    socket.flush()
    written = socket.waitForBytesWritten(500)
    socket.disconnectFromServer()
    return written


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
    app.setApplicationVersion("0.04.1")
    app.setQuitOnLastWindowClosed(False)

    data_dir = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    data_dir.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(data_dir / "night-light-mini.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        message = b"BACKGROUND" if args.background else b"SHOW"
        if _notify_running_instance(message):
            return 0
        QMessageBox.information(
            None,
            "Night Light Mini",
            "התוכנה כבר פועלת, אך לא הצלחתי ליצור קשר עם החלון הקיים. "
            "נסה לפתוח אותה דרך סמל מגש המערכת או להפעיל מחדש את המחשב.",
        )
        return 0

    server = QLocalServer(app)
    if not server.listen(SINGLE_INSTANCE_SERVER):
        # Remove an orphaned local socket left by an interrupted shutdown.
        QLocalServer.removeServer(SINGLE_INSTANCE_SERVER)
        if not server.listen(SINGLE_INSTANCE_SERVER):
            lock.unlock()
            QMessageBox.critical(
                None,
                "Night Light Mini",
                "לא ניתן להפעיל את מנגנון התקשורת של התוכנה:\n" + server.errorString(),
            )
            return 1

    settings = QSettings("AvrahamProjects", "NightLightMini")
    overlay = OverlayManager()
    window = NightLightWindow(overlay, settings, start_in_background=args.background)

    def handle_new_connections():
        while server.hasPendingConnections():
            client = server.nextPendingConnection()
            if client is None:
                continue

            def read_request(connection=client):
                request = bytes(connection.readAll()).strip().upper()
                if request.startswith(b"SHOW"):
                    window.show_window()

            client.readyRead.connect(read_request)
            client.disconnected.connect(client.deleteLater)
            if client.bytesAvailable():
                read_request()

    server.newConnection.connect(handle_new_connections)

    def cleanup():
        server.close()
        QLocalServer.removeServer(SINGLE_INSTANCE_SERVER)
        lock.unlock()

    app.aboutToQuit.connect(overlay.close)
    app.aboutToQuit.connect(cleanup)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
