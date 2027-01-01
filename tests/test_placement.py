"""Run with python tests/test_placement.py on Windows."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
import placement
from window_edges import logical_rect
from ctypes import wintypes
from PyQt6.QtCore import QPoint, QRect


class Display:
    def __init__(self, name, area):
        self.name = lambda: name
        self.availableGeometry = lambda: area


class PlacementTests(unittest.TestCase):
    def test_window_geometry(self):
        area = QRect(-1920, -200, 1280, 680)
        screen = Display("left", area)
        screen.geometry = lambda: area
        screen.devicePixelRatio = lambda: 1.5
        rect = logical_rect(wintypes.RECT(-1770, 100, -870, 700), screen)
        self.assertEqual(rect, QRect(-1820, 0, 600, 400))
        for scale in (2, 3, 4):
            seat = placement.window_seat(rect, area, .5, scale)
            self.assertEqual(seat, QPoint(-1520, -16*scale))
            self.assertIsNone(placement.window_seat(area, area, .5, scale))
            self.assertIsNone(placement.window_seat(QRect(-1710, 0, 60, 80), area, .5, scale))
            bottom = placement.desktop_seat(seat, area, scale)
            self.assertEqual(bottom.y()+16*scale, area.bottom()+1)

    def test_edge_controls_and_relaunch(self):
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(app, "SETTINGS_FILE", os.path.join(tmp, "settings.json")),
              patch.object(app.PetWidget, "apply_window_flags")):
            pet = app.PetWidget(monitor_input=False)
            try:
                area = qt.primaryScreen().availableGeometry()
                pet.settle_position(area.center())
                pet.sit_action.trigger()
                for _ in range(40):
                    pet.update_animation()
                self.assertTrue(pet.perched)
                self.assertEqual(pet.pos().y()+pet.pet_center().y()+48, area.bottom()+1)
                self.assertTrue(app.load_settings()["position"]["bottom"])
                pet.leave_edge()
                pet.restore_position()
                self.assertTrue(pet.perched)
                pet.edge_action.trigger()
                self.assertFalse(pet.perched)
                self.assertFalse(pet.sit_action.isEnabled())
                self.assertFalse(pet.drop_at_edge(area.bottomRight()))
                pet.settings_window.edge_cb.click()
                self.assertTrue(pet.drop_at_edge(area.bottomRight()))
                pet.bring_back()
                self.assertFalse(pet.perched)
                self.assertEqual(pet.pos()+pet.pet_center(), area.center())
            finally:
                pet.cleanup()
                pet.tray_icon.hide()
                pet.close()

    def test_native_window_attachment(self):
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(app, "SETTINGS_FILE", os.path.join(tmp, "settings.json")),
              patch.object(app.PetWidget, "apply_window_flags")):
            area = qt.primaryScreen().availableGeometry()
            window = app.QWidget()
            window.setWindowFlags(app.Qt.WindowType.FramelessWindowHint)
            window.setAttribute(app.Qt.WidgetAttribute.WA_ShowWithoutActivating)
            window.setWindowOpacity(0)
            window.setGeometry(area.center().x()-180, area.center().y(), 360, 160)
            window.show()
            qt.processEvents()
            self.addCleanup(window.close)
            pet = app.PetWidget(monitor_input=False)
            try:
                detector = pet.detector
                hwnd = int(window.winId())
                # Isolate enumeration from the user's desktop, then simulate
                # another process owning this real, transparent test window.
                detector.enumerate = lambda visit, _: visit(hwnd, 0)
                self.assertIsNone(detector.frame(hwnd))
                def external(handle, pid):
                    app.ctypes.cast(pid, app.ctypes.POINTER(wintypes.DWORD))[0] = os.getpid()+1
                detector.owner = external
                for character in ("nyx", "billy"):
                    pet.character_actions[character].trigger()
                    start = window.pos()+QPoint(window.width()//2, -48)
                    pet.settle_position(start)
                    self.assertTrue(pet.drop_at_edge(start))
                    for _ in range(25):
                        pet.update_animation()
                    self.assertEqual(pet.sheet_pose("IDLE")[0], "PERCH")
                    window.move(window.pos()+QPoint(20, 18))
                    window.resize(window.width()+80, 160)
                    qt.processEvents()
                    pet.update_animation()
                    target = window.pos()+QPoint(window.width()//2, -48)
                    self.assertLessEqual((pet.pos()+pet.pet_center()-target).manhattanLength(), 2)
                    self.assertIsNotNone(pet.attachment)
                    self.assertNotIn("hwnd", pet.settings["position"])
                    self.assertFalse(pet.grab().isNull())
                    self.assertIsNone(detector.follow(type(pet.attachment)(hwnd, 0, .5), qt.screens(), 3))
                    with patch.object(detector, "maximized", return_value=True):
                        self.assertIsNone(detector.follow(pet.attachment, qt.screens(), 3))
                    with patch.object(detector, "minimized", return_value=True):
                        pet.update_animation()
                        self.assertIsNone(pet.attachment)
                    for _ in range(40):
                        pet.update_animation()
                    self.assertEqual((pet.pos()+pet.pet_center()).y()+48, area.bottom()+1)
            finally:
                pet.cleanup()
                pet.tray_icon.hide()
                pet.close()

    def test_monitor_layout(self):
        main = Display("main", QRect(0, 40, 1600, 860))
        left = Display("left", QRect(-1920, -200, 1920, 1040))
        for scale in (2, 3, 4):
            safe = placement.bounds(left.availableGeometry(), scale)
            for point in (safe.topLeft(), safe.bottomRight(), QPoint(-234, 352)):
                saved = placement.remember(point, left, scale)
                self.assertEqual(placement.restore(saved, [main, left], main, scale), point)
                fallback = placement.restore(saved, [main], main, scale)
                self.assertTrue(placement.bounds(main.availableGeometry(), scale).contains(fallback))
                self.assertEqual(placement.restore(saved, [left, main], main, scale), point)

    def test_bad_coordinates_and_resize(self):
        main = Display("main", QRect(0, 0, 1920, 1040))
        for invalid in (None, [], {}, {"x": -1, "y": .2}, {"x": "1", "y": 3}):
            self.assertEqual(placement.restore(invalid, [main], main, 3),
                             placement.bounds(main.availableGeometry(), 3).bottomRight())
        old = placement.bounds(main.availableGeometry(), 2).bottomRight()
        saved = placement.remember(old, main, 2)
        small = Display("main", QRect(80, 0, 800, 560))
        self.assertEqual(placement.restore(saved, [small], small, 4),
                         placement.bounds(small.availableGeometry(), 4).bottomRight())

    def test_relaunch_and_tray(self):
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(app, "SETTINGS_FILE", os.path.join(tmp, "settings.json")),
              patch.object(app.MonitorThread, "start"),
              patch.object(app.PetWidget, "apply_window_flags")):
            screen = app.QApplication.primaryScreen()
            area = screen.availableGeometry()
            first = app.PetWidget()
            first.settle_position(area.topLeft())
            second = app.PetWidget()
            try:
                self.assertEqual(second.pos(), first.pos())
                self.assertEqual(second.pos()+second.pet_center(), placement.bounds(area, 3).topLeft())
                second.tray_icon.activated.emit(app.QSystemTrayIcon.ActivationReason.DoubleClick)
                self.assertEqual(second.pos()+second.pet_center(), area.center())
                self.assertEqual(app.load_settings()["position"], second.settings["position"])
            finally:
                for pet in (first, second):
                    pet.cleanup()
                    pet.tray_icon.hide()
                    pet.close()


if __name__ == "__main__":
    qt = app.QApplication([])
    unittest.main()
