"""Run with python tests/test_settings_store.py. Never use the user's real profile."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from settings_store import settings_path


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "profile" / "settings.json"
        override = patch.object(app, "SETTINGS_FILE", str(self.file))
        override.start()
        self.addCleanup(override.stop)
        self.store = app.profile_store()

    def test_migrate_once_and_switch_to_portable(self):
        legacy = self.root / "settings.json"
        old = dict(sprite_character="billy", accessory="wizard", coat_preset="espresso",
                   position={"x": .23, "y": .77, "display": "HP"},
                   reminders=[{"time": "2030-09-12T08:20:00", "message": "Breakfast 🐾"}],
                   pending_alerts=["Meeting"], custom_value=17)
        legacy.write_text(json.dumps(old))
        raw = legacy.read_bytes()
        self.store.legacy = legacy
        loaded = self.store.load()
        self.assertEqual(legacy.read_bytes(), raw)
        for key in old:
            self.assertEqual(loaded[key], old[key])
        loaded["accessory"] = "party"
        self.assertTrue(self.store.save(loaded))
        self.assertEqual(self.store.load()["accessory"], "party")
        self.assertEqual(settings_path(self.root, self.root), self.root/"Nyx"/"settings.json")
        (self.root/"nyx.portable").touch()
        self.assertEqual(settings_path(self.root, self.root), legacy)

    def test_write_interrupted_and_retry(self):
        data = self.store.load()
        initial = self.file.read_bytes()
        data["sprite_character"] = "billy"
        replace = os.replace
        def interrupt(src, dest):
            if dest == self.file:
                raise PermissionError("read-only folder")
            replace(src, dest)
        with patch("settings_store.os.replace", side_effect=interrupt):
            self.assertFalse(self.store.save(data))
        self.assertIn("read-only", self.store.error)
        self.assertEqual(self.file.read_bytes(), initial)
        self.assertEqual(self.store.backup.read_bytes(), initial)
        self.assertFalse(list(self.file.parent.glob("*.tmp")))
        self.assertTrue(self.store.save(data))
        self.assertEqual(app.load_settings()["sprite_character"], "billy")

    def test_process_exit_during_replacement(self):
        self.store.save({"sprite_character": "billy"})
        child = """
import os, sys
from pathlib import Path
import app
app.SETTINGS_FILE = sys.argv[1]
store = app.profile_store()
replace = os.replace
def stop_before_publish(src, dst):
    if Path(dst) == store.path:
        os._exit(42)
    replace(src, dst)
os.replace = stop_before_publish
store.save({"sprite_character": "nyx"})
"""
        result = subprocess.run([sys.executable, "-c", child, str(self.file)],
                                cwd=Path(app.__file__).parent, timeout=20)
        self.assertEqual(result.returncode, 42)
        self.assertEqual(app.load_settings()["sprite_character"], "billy")

    def test_corruption_and_backup(self):
        self.store.save({"sprite_character": "billy"})
        self.store.save({"sprite_character": "nyx"})
        damaged = b'{"sprite_character":'
        self.file.write_bytes(damaged)
        self.assertEqual(app.load_settings()["sprite_character"], "billy")
        self.assertEqual(self.file.with_suffix(".json.corrupt").read_bytes(), damaged)
        self.assertEqual(json.loads(self.file.read_bytes())["sprite_character"], "billy")
        self.file.write_bytes(b"[]")
        self.store.backup.write_bytes(b"invalid")
        self.assertEqual(self.store.load()["sprite_character"], "nyx")
        self.assertIn("defaults", self.store.notice)

    def test_future_version_is_write_protected(self):
        self.store.load()
        future = b'{"schema_version": 999}'
        self.file.write_bytes(future)
        self.assertFalse(self.store.save(self.store.load()))
        self.assertEqual(self.file.read_bytes(), future)

    def test_repair_and_isolation(self):
        self.store.save({"scale_factor": "3", "sprite_character": [], "pending_alerts": [None, "Keep"],
                         "pomo_focus_min": -1, "accessory": [], "coat_preset": "charcoal",
                         "reminders": [5, {"time": "bad", "message": "bad"}]})
        data = self.store.load()
        self.assertEqual(data["pending_alerts"], ["Keep"])
        self.assertEqual(data["coat_preset"], "slate")
        for name in ("pomo_focus_min", "scale_factor", "sprite_character", "accessory", "reminders"):
            self.assertEqual(data[name], app.DEFAULT_SETTINGS[name])
        data["reminders"].append({})
        self.assertEqual(app.DEFAULT_SETTINGS["reminders"], [])

    def test_crash_then_clean_exit(self):
        with (patch.object(app.MonitorThread, "start"), patch.object(app.PetWidget, "setupTray"),
              patch.object(app.PetWidget, "apply_window_flags")):
            first = app.PetWidget()
            first.settings["pomodoro_enabled"] = True
            first.current_task = "Review"
            first.pinned_message = "Keep me"
            first.toggle_alarm()
            with patch("app.time.time", return_value=time.time()+120):
                resumed = app.PetWidget()
            self.assertEqual(resumed.current_task, "Review")
            self.assertEqual(resumed.pinned_message, "Keep me")
            self.assertTrue(1379 <= resumed.pomo_seconds <= 1380)
            resumed.cleanup()
            self.assertNotIn("_session", app.load_settings())
            self.assertNotIn("_session", json.loads(self.store.backup.read_bytes()))
            first.cleanup()
            self.store.save({"pomodoro_enabled": True, "_session": {"mode":"break", "end":1}})
            expired = app.PetWidget()
            self.assertFalse(expired.pomo_active)
            self.assertIn("Break finished", expired.pending[0])
            expired.cleanup()


if __name__ == "__main__":
    qt = app.QApplication([])
    unittest.main()
