"""Check palette fidelity, layer rules and compatibility with pre-wardrobe profiles."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from wardrobe import ACCESSORIES, NECK, ACCENTS, COATS, ORIGINAL, dress, profiles, ramp, sprite


class WardrobeTests(unittest.TestCase):
    def test_old_and_damaged_profiles(self):
        looks = profiles({"accessory": "wizard"})
        self.assertEqual(looks["nyx"]["current"]["hat"], "wizard")
        self.assertEqual(looks["billy"]["current"]["hat"], "wizard")
        data = {"nyx": {"current": {"coat": "cream", "neck": "bell", "hat": []},
                        "slots": [[], 123, {"accent": "missing"}, {}]}, "billy": None}
        clean = profiles({"outfits": data})
        self.assertEqual(clean["nyx"]["current"], dict(ORIGINAL, neck="bell"))
        self.assertEqual(clean["nyx"]["slots"], [None, None, ORIGINAL])
        self.assertEqual(clean["billy"]["current"], ORIGINAL)

    def test_accessory_art_and_visibility(self):
        for kind, items in (("neck", NECK), ("hat", ACCESSORIES)):
            for key, item in items.items():
                if key == "none":
                    continue
                for accent in ACCENTS:
                    self.assertFalse(sprite(kind, key, accent).isNull())
                self.assertEqual(len(set(map(len, item["sprite"]))), 1)
                for cat in COATS:
                    for scale in (2, 3, 4):
                        for pose in ("IDLE", "SLEEPING", "TYPING", "TILT", "VIBING", "STRETCHING"):
                            layer = app.QPixmap(180, 180)
                            layer.fill(app.Qt.GlobalColor.transparent)
                            empty = layer.toImage()
                            painter = app.QPainter(layer)
                            dress(painter, dict(ORIGINAL, **{kind: key}), cat, 90, 60, scale, pose, 12)
                            painter.end()
                            hidden = ("TYPING", "VIBING", "STRETCHING") if kind == "hat" else (
                                "SLEEPING", "STRETCHING")
                            self.assertEqual(layer.toImage() == empty, pose in hidden, (key, cat, pose))

    def test_all_coats_preserve_shading_and_alpha(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                app, "SETTINGS_FILE", str(Path(tmp)/"test.json")), patch.object(
                app.PetWidget, "apply_window_flags"), patch.object(app.QSystemTrayIcon, "show"):
            pet = app.PetWidget(monitor_input=False)
            try:
                for cat, coats in COATS.items():
                    pet.settings_window.set_character(cat)
                    for pose, row in pet.atlas[1]["animations"].items():
                        for index in (0, len(row["head"])//2):
                            for coat in coats:
                                pet.outfit["coat"] = coat
                                image = pet.sheet_frame(pose, index, 8).toImage()
                                pixels = memoryview(image.bits().asarray(image.sizeInBytes())).cast("I")
                                if coat == "original":
                                    original = list(pixels)
                                else:
                                    colors = ramp(cat, coat)
                                    self.assertEqual(list(pixels), [colors.get(p, p) for p in original])
                                    self.assertNotEqual(list(pixels), original)
                self.assertLessEqual(len(pet.sheet_cache), 32)
            finally:
                pet.cleanup()
                pet.tray_icon.hide()
                pet.close()


if __name__ == "__main__":
    qt = app.QApplication([])
    unittest.main()
