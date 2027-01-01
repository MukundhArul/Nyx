"""Windows fullscreen detection. Compare physical client and monitor rectangles."""
import ctypes as ct
import os
from ctypes import wintypes as wt


class MonitorInfo(ct.Structure):
    _fields_ = [("size", wt.DWORD), ("screen", wt.RECT), ("work", wt.RECT),
                ("flags", wt.DWORD), ("name", wt.WCHAR * 32)]


def fills_display(client, monitor):
    # Allow rounding at fractional display scales, but not a missing taskbar.
    return all(abs(a - b) <= 2 for a, b in zip(client, monitor))


class FullscreenDetector:
    def __init__(self):
        # Private bindings keep the existing media monitor's ctypes calls independent.
        api = ct.WinDLL("user32")
        hwnd = wt.HWND
        def bind(name, result, *args):
            fn = getattr(api, name)
            fn.argtypes, fn.restype = args, result
            return fn
        self.foreground = bind("GetForegroundWindow", hwnd)
        self.monitor = bind("MonitorFromWindow", wt.HANDLE, hwnd, wt.DWORD)
        self.info = bind("GetMonitorInfoW", wt.BOOL, wt.HANDLE, ct.POINTER(MonitorInfo))
        self.visible = bind("IsWindowVisible", wt.BOOL, hwnd)
        self.minimized = bind("IsIconic", wt.BOOL, hwnd)
        self.owner = bind("GetWindowThreadProcessId", wt.DWORD, hwnd, ct.POINTER(wt.DWORD))
        self.class_name = bind("GetClassNameW", ct.c_int, hwnd, wt.LPWSTR, ct.c_int)
        self.style = bind("GetWindowLongW", wt.LONG, hwnd, ct.c_int)
        self.rect = bind("GetClientRect", wt.BOOL, hwnd, ct.POINTER(wt.RECT))
        self.origin = bind("ClientToScreen", wt.BOOL, hwnd, ct.POINTER(wt.POINT))
        self.last = None

    def display(self, window):
        if not window:
            return None
        handle = self.monitor(window, 0)
        info = MonitorInfo()
        info.size = ct.sizeof(info)
        if handle and self.info(handle, ct.byref(info)):
            return info
        return None

    def on_screen(self, origin):
        # Qt on Windows retains native screen origins even with mixed DPI.
        # QScreen.name() may be a product label instead of a Win32 device ID.
        def matches(info):
            return info and (info.screen.left, info.screen.top) == origin

        window = self.foreground()
        info = self.display(window)
        # Switching focus to a second display should not uncover a playing video.
        if not matches(info):
            window = self.last
            info = self.display(window)
        self.last = None
        if not matches(info):
            return False
        if not self.visible(window) or self.minimized(window):
            return False
        pid = wt.DWORD()
        self.owner(window, ct.byref(pid))
        if pid.value == os.getpid():
            return False
        kind = ct.create_unicode_buffer(128)
        self.class_name(window, kind, len(kind))
        if kind.value in {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"}:
            return False
        style = self.style(window, -16)  # GWL_STYLE
        if style & 0x00C00000 == 0x00C00000 and style & 0x01000000:  # captioned, maximized
            return False
        rect, pt = wt.RECT(), wt.POINT()
        if not self.rect(window, ct.byref(rect)) or not self.origin(window, ct.byref(pt)):
            return False
        screen = info.screen
        if fills_display((pt.x, pt.y, pt.x + rect.right, pt.y + rect.bottom),
                         (screen.left, screen.top, screen.right, screen.bottom)):
            self.last = window
            return True
        return False
