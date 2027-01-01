"""Read visible Windows frame bounds for an explicitly dropped sprite."""
import ctypes as ct
from ctypes import wintypes as wt
from dataclasses import dataclass
import os

from PyQt6.QtCore import QRect

from fullscreen import FullscreenDetector
from placement import window_seat


@dataclass(frozen=True)
class Attachment:
    hwnd: int
    pid: int
    fraction: float


def logical_rect(rect, screen):
    # Qt keeps the native monitor origin. Scale distances, not the origin.
    x, y = screen.geometry().getCoords()[:2]
    ratio = screen.devicePixelRatio()
    return QRect(x + round((rect.left-x)/ratio), y + round((rect.top-y)/ratio),
                 round((rect.right-rect.left)/ratio), round((rect.bottom-rect.top)/ratio))


class WindowEdges(FullscreenDetector):
    def __init__(self):
        super().__init__()
        api = ct.WinDLL("user32")
        self.callback = ct.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
        self.enumerate = api.EnumWindows
        self.enumerate.argtypes = [self.callback, wt.LPARAM]
        self.maximized = api.IsZoomed
        self.maximized.argtypes = [wt.HWND]
        self.attr = ct.WinDLL("dwmapi").DwmGetWindowAttribute
        self.attr.argtypes = [wt.HWND, wt.DWORD, ct.c_void_p, wt.DWORD]
        self.attr.restype = wt.LONG

    def frame(self, hwnd):
        if not self.visible(hwnd) or self.minimized(hwnd):
            return None
        pid = wt.DWORD()
        self.owner(hwnd, ct.byref(pid))
        if not pid.value or pid.value == os.getpid():
            return None
        cloaked = wt.DWORD()
        self.attr(hwnd, 14, ct.byref(cloaked), ct.sizeof(cloaked))  # DWMWA_CLOAKED
        rect = wt.RECT()
        if cloaked.value or self.attr(hwnd, 9, ct.byref(rect), ct.sizeof(rect)) != 0:
            return None  # DWMWA_EXTENDED_FRAME_BOUNDS excludes invisible resize borders.
        return pid.value, rect

    def eligible(self, hwnd):
        if self.maximized(hwnd) or self.style(hwnd, -20) & 0x80:  # WS_EX_TOOLWINDOW
            return False
        kind = ct.create_unicode_buffer(128)
        self.class_name(hwnd, kind, len(kind))
        return kind.value not in {"Progman", "WorkerW", "Shell_TrayWnd",
                                  "Shell_SecondaryTrayWnd", "#32768"}

    def find(self, point, screen, scale):
        # Enumerate in front-to-back order only on release. Don't attach
        # through a covering window, or to a different display's ledge.
        result = None
        feet = point.y() + 16*scale
        area = screen.availableGeometry()

        @self.callback
        def visit(hwnd, _):
            nonlocal result
            frame = self.frame(hwnd)
            if not frame:
                return True
            pid, native = frame
            rect = logical_rect(native, screen)
            if not rect.left() <= point.x() <= rect.right():
                return True
            if abs(feet-rect.top()) <= max(28, 10*scale) and self.eligible(hwnd):
                fraction = (point.x()-rect.left())/rect.width()
                seat = window_seat(rect, area, fraction, scale)
                if seat is not None and abs(seat.x()-point.x()) <= 10*scale:
                    result = Attachment(hwnd, pid, fraction), seat
                    return False
            return not rect.contains(point.x(), feet)

        self.enumerate(visit, 0)
        return result

    def follow(self, attachment, screens, scale):
        frame = self.frame(attachment.hwnd)
        if not frame or frame[0] != attachment.pid or not self.eligible(attachment.hwnd):
            return None
        info = self.display(attachment.hwnd)
        if info:
            for screen in screens:
                if screen.geometry().getCoords()[:2] == (info.screen.left, info.screen.top):
                    return window_seat(logical_rect(frame[1], screen), screen.availableGeometry(),
                                       attachment.fraction, scale)
        return None
