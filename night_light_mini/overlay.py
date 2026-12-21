"""Cross-platform, click-through warm-color screen overlay."""

from __future__ import annotations

import ctypes
import ctypes.util
import logging
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QGuiApplication
from PySide6.QtWidgets import QWidget

LOG = logging.getLogger(__name__)


class ColorOverlay(QWidget):
    """A transparent, always-on-top tint covering one physical display."""

    def __init__(self, screen, parent=None):
        flags = (
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        super().__init__(parent, flags)
        self._screen = screen
        self._alpha = 70
        self._input_ready = False
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setGeometry(screen.geometry())

    def set_alpha(self, alpha: int) -> None:
        self._alpha = max(0, min(135, int(alpha)))
        self.update()

    def paintEvent(self, event):  # noqa: N802 - Qt API name
        if self._alpha <= 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        # A warm amber tint reduces the blue component reaching the display.
        painter.fillRect(self.rect(), QColor(255, 151, 48, self._alpha))
        painter.end()

    def showEvent(self, event):  # noqa: N802 - Qt API name
        super().showEvent(event)
        self._input_ready = self._make_click_through()

    def _make_click_through(self) -> bool:
        if sys.platform == "win32":
            return _make_windows_click_through(int(self.winId()))
        if sys.platform.startswith("linux"):
            session = os.environ.get("XDG_SESSION_TYPE", "").lower()
            platform_name = os.environ.get("QT_QPA_PLATFORM", "").lower()
            if session == "wayland" or platform_name.startswith("wayland"):
                LOG.error("Wayland is not supported in this first version; use an X11 session.")
                return False
            return _make_x11_click_through(int(self.winId()))
        LOG.error("Unsupported operating system for click-through overlays: %s", sys.platform)
        return False


class OverlayManager:
    """Maintains one click-through overlay per connected display."""

    def __init__(self):
        self._overlays: dict[object, ColorOverlay] = {}
        self._enabled = False
        self._intensity = 55
        app = QGuiApplication.instance()
        if app is not None:
            app.screenAdded.connect(self._screens_changed)
            app.screenRemoved.connect(self._screens_changed)

    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_filter(self, enabled: bool, intensity: int) -> None:
        self._enabled = bool(enabled)
        self._intensity = max(10, min(100, int(intensity)))
        if not self._enabled:
            for overlay in self._overlays.values():
                overlay.hide()
            return
        self._show_on_all_screens()

    def _screens_changed(self, *_args) -> None:
        if self._enabled:
            self._show_on_all_screens()

    def _show_on_all_screens(self) -> None:
        app = QGuiApplication.instance()
        if app is None:
            return
        screens = list(app.screens())
        current = set(screens)

        for old_screen in list(self._overlays):
            if old_screen not in current:
                self._overlays.pop(old_screen).close()

        alpha = round(self._intensity * 1.25)
        for screen in screens:
            overlay = self._overlays.get(screen)
            if overlay is None:
                overlay = ColorOverlay(screen)
                self._overlays[screen] = overlay
            overlay.setGeometry(screen.geometry())
            overlay.set_alpha(alpha)
            if not overlay.isVisible():
                overlay.show()
            else:
                overlay.raise_()
            if not overlay._input_ready:
                overlay.hide()
                self.disable()
                raise RuntimeError(
                    "לא ניתן להפעיל שכבת מסך שאינה חוסמת לחיצות. "
                    "בדוק שהמערכת פועלת בסביבת X11 נתמכת."
                )

    def disable(self) -> None:
        self._enabled = False
        for overlay in self._overlays.values():
            overlay.hide()

    def close(self) -> None:
        self.disable()
        for overlay in self._overlays.values():
            overlay.close()
        self._overlays.clear()


def _make_windows_click_through(hwnd: int) -> bool:
    """Apply documented Win32 extended styles to pass mouse input through."""
    try:
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        get_long = getattr(user32, "GetWindowLongPtrW", user32.GetWindowLongW)
        set_long = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
        get_long.argtypes = [ctypes.c_void_p, ctypes.c_int]
        get_long.restype = ctypes.c_ssize_t
        set_long.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
        set_long.restype = ctypes.c_ssize_t

        GWL_EXSTYLE = -20
        WS_EX_LAYERED = 0x00080000
        WS_EX_TRANSPARENT = 0x00000020
        WS_EX_TOOLWINDOW = 0x00000080
        WS_EX_NOACTIVATE = 0x08000000
        styles = get_long(ctypes.c_void_p(hwnd), GWL_EXSTYLE)
        styles |= WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
        set_long(ctypes.c_void_p(hwnd), GWL_EXSTYLE, styles)

        user32.SetWindowPos.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, ctypes.c_uint,
        ]
        user32.SetWindowPos.restype = ctypes.c_int
        HWND_TOPMOST = ctypes.c_void_p(-1)
        SWP_NOMOVE = 0x0002
        SWP_NOSIZE = 0x0001
        SWP_NOACTIVATE = 0x0010
        SWP_SHOWWINDOW = 0x0040
        ok = user32.SetWindowPos(
            ctypes.c_void_p(hwnd), HWND_TOPMOST, 0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW,
        )
        if not ok:
            LOG.error("SetWindowPos failed: %s", ctypes.get_last_error())
        return bool(ok)
    except Exception:
        LOG.exception("Could not make Windows overlay click-through")
        return False


def _make_x11_click_through(window_id: int) -> bool:
    """Set the X11 ShapeInput region to empty so all input reaches windows below."""
    display = None
    try:
        x11_path = ctypes.util.find_library("X11")
        xext_path = ctypes.util.find_library("Xext")
        if not x11_path or not xext_path:
            LOG.error("libX11 or libXext was not found")
            return False
        x11 = ctypes.CDLL(x11_path)
        xext = ctypes.CDLL(xext_path)

        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        x11.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        display = x11.XOpenDisplay(None)
        if not display:
            LOG.error("Could not connect to the X11 display")
            return False

        event_base = ctypes.c_int()
        error_base = ctypes.c_int()
        xext.XShapeQueryExtension.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)
        ]
        xext.XShapeQueryExtension.restype = ctypes.c_int
        if not xext.XShapeQueryExtension(display, ctypes.byref(event_base), ctypes.byref(error_base)):
            LOG.error("The X11 Shape extension is unavailable")
            return False

        # ShapeInput=2, ShapeSet=0, Unsorted=0. An empty input region
        # makes the full-screen window completely transparent to mouse input.
        xext.XShapeCombineRectangles.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
            ctypes.c_int,
        ]
        xext.XShapeCombineRectangles.restype = None
        xext.XShapeCombineRectangles(
            display, ctypes.c_ulong(window_id), 2, 0, 0,
            None, 0, 0, 0,
        )
        x11.XSync(display, 0)
        return True
    except Exception:
        LOG.exception("Could not make X11 overlay click-through")
        return False
    finally:
        if display:
            try:
                x11.XCloseDisplay(display)
            except Exception:
                pass
