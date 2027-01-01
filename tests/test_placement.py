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
from PyQt6.QtCore import QPoint, QRect


class Display:
    def __init__(self, name, area):
        self.name = lambda: name
        self.availableGeometry = lambda: area


class PlacementTests(unittest.TestCase):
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
