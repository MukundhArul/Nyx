"""Windows regression checks with a transparent test window and no input hooks."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from fullscreen import FullscreenDetector, fills_display
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt


class FocusTests(unittest.TestCase):
    def test_rectangles(self):
        monitor = (-1920, -100, 0, 980)
        self.assertTrue(fills_display((-1919, -100, 0, 980), monitor))
        self.assertFalse(fills_display((-1920, -100, 0, 940), monitor))
        self.assertFalse(fills_display((0, 0, 1920, 1080), monitor))

    def test_native_fullscreen_and_maximized(self):
        detector = FullscreenDetector()
        window = app.QWidget()
        window.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        window.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        window.setWindowOpacity(0)
        screen = qt.primaryScreen()
        area = screen.geometry()
        origin = area.getCoords()[:2]
        window.setGeometry(area)
        window.show()
        self.addCleanup(window.close)
        qt.processEvents()
        detector.foreground = lambda: int(window.winId())
        self.assertFalse(detector.on_screen(origin))  # Nyx's own windows
        detector.owner = lambda *_: None
        self.assertFalse(detector.on_screen((area.right()+1, area.top())))
        self.assertTrue(detector.on_screen(origin))
        # Focus moves elsewhere, but the fullscreen window stays on this screen.
        detector.foreground = lambda: None
        self.assertTrue(detector.on_screen(origin))
        window.resize(area.width(), area.height()-50)
        qt.processEvents()
        self.assertFalse(detector.on_screen(origin))
        detector.foreground = lambda: int(window.winId())
        window.setGeometry(area)
        qt.processEvents()
        detector.style = lambda *_: 0x01C00000
        self.assertFalse(detector.on_screen(origin))
        detector.style = lambda *_: 0
        window.hide()
        self.assertFalse(detector.on_screen(origin))

    def test_visibility_and_delivery(self):
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(app, "SETTINGS_FILE", os.path.join(tmp, "settings.json")),
              patch.object(app.MonitorThread, "start"),
              patch("winsound.PlaySound") as sound):
            pet = app.PetWidget()
            try:
                pet.visibility_timer.stop()
                pet.show()
                start = pet.pos()
                pet.detector.on_screen = lambda _: True
                pet.check_fullscreen()
                self.assertTrue(pet.isHidden() and not pet.anim_timer.isActive())
                self.assertTrue(pet.logic_timer.isActive())
                pet.detector.on_screen = lambda _: False
                pet.check_fullscreen()
                self.assertTrue(pet.isHidden())
                pet.check_fullscreen()
                self.assertTrue(pet.isVisible())
                self.assertEqual(start, pet.pos())
                pet.detector.on_screen = lambda _: True
                pet.check_fullscreen()
                pet.quiet_action.trigger()
                self.assertTrue(pet.settings_window.quiet_cb.isChecked())
                pet.detector.on_screen = lambda _: False
                pet.check_fullscreen()
                self.assertTrue(pet.fullscreen)
                pet.check_fullscreen()
                self.assertFalse(pet.fullscreen)
                self.assertTrue(pet.isHidden())
                pet.settings["reminders"] = [
                    {"message": s, "time": "2000-01-01T10:00:00"} for s in ("First", "Second")]
                pet.pinned_message = "Keep this"
                pet.water_timer = 3599
                pet.stretch_timer = 1799
                pet.pomo_active = True
                pet.pomo_seconds = 0
                pet.update_logic()
                self.assertEqual(pet.pomo_mode, "break")
                self.assertEqual(pet.pending[:2], ["First", "Second"])
                self.assertEqual(len(pet.pending), 5)
                self.assertEqual(app.load_settings()["pending_alerts"], pet.pending)
                sound.assert_not_called()
                pet.settings_window.quiet_cb.click()
                self.assertFalse(pet.quiet_action.isChecked())
                self.assertTrue(pet.isVisible() and pet.anim_timer.isActive())
                self.assertEqual(pet.pos(), start)
                self.assertTrue(pet.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
                pet.grab()
                QTest.mouseClick(pet, Qt.MouseButton.LeftButton, pos=pet.bubble_interactive_rect.center())
                self.assertEqual(pet.pending[0], "Second")
                self.assertEqual(pet.pinned_message, "Keep this")
                pet.detector.on_screen = lambda _: True
                pet.check_fullscreen()
                pet.settings_window.fullscreen_cb.click()
                self.assertTrue(pet.isVisible())
                self.assertFalse(app.load_settings()["hide_fullscreen"])
            finally:
                pet.cleanup()
                pet.tray_icon.hide()
                pet.close()


if __name__ == "__main__":
    qt = app.QApplication([])
    unittest.main()
