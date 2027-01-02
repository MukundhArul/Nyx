"""Exercise Settings and tray actions without reading the user's profile."""
import os
from datetime import datetime, timedelta
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QDateTime
import app


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = app.QApplication.instance() or app.QApplication([])

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for mock in (patch.object(app, "SETTINGS_FILE", str(Path(temp.name) / "settings.json")),
                     patch.object(app.MonitorThread, "start"),
                     patch.object(app.PetWidget, "apply_window_flags"),
                     patch.object(app.QSystemTrayIcon, "show")):
            mock.start()
            self.addCleanup(mock.stop)
        self.pet = app.PetWidget()
        self.window = self.pet.settings_window
        for timer in (self.pet.anim_timer, self.pet.logic_timer, self.pet.visibility_timer):
            timer.stop()
        self.addCleanup(self.pet.deleteLater)
        self.addCleanup(self.window.hide)

    def test_particle_nap_reverses_from_current_pose(self):
        pet = self.pet
        pet.generator_action.trigger()
        cat = pet.cat
        for steps, wake, limit in (
            (22, pet.on_input_activity, 8),
            (cat.SETTLE_TICKS, pet.on_input_activity, cat.WAKE_TICKS),
            (cat.SETTLE_TICKS, pet.on_typing_activity, cat.QUICK_WAKE_TICKS),
        ):
            pet.state = "SLEEPING"
            for _ in range(steps):
                previous = cat.nap
                pet.update_animation()
                self.assertGreater(cat.nap, previous)
            if steps == cat.SETTLE_TICKS:
                self.assertAlmostEqual(cat.nap, 1.)
                self.assertAlmostEqual(cat.head_x, -5.)
            wake()
            for _ in range(limit):
                previous = cat.nap
                pet.update_animation()
                self.assertLess(cat.nap, previous)
                if not cat.nap:
                    break
            self.assertEqual(cat.nap, 0.)
            self.assertEqual(cat.sleep_time, 0.)
            self.assertNotEqual(pet.state, "WAKING")
            self.assertFalse(pet.is_blinking)

    def test_reactions_and_appearance(self):
        pet, window = self.pet, self.window
        pet.character_actions["billy"].trigger()
        self.assertTrue(window.character_buttons["billy"].isChecked())
        pet.size_actions[4].trigger()
        self.assertEqual(pet.scale_factor, 4)
        window.size_buttons[0][0].click()
        self.assertTrue(pet.size_actions[2].isChecked())
        pet.generator_action.trigger()
        self.assertTrue(window.generator_button.isChecked())
        self.assertFalse(pet.character_menu.isEnabled())
        pet.play_action.trigger()
        self.assertFalse(window.play_cb.isChecked())
        self.assertFalse(window.scroll_cb.isEnabled())
        self.assertFalse(pet.scroll_action.isEnabled())
        self.assertTrue(window.scroll_cb.accessibleDescription())
        window.sheet_button.click()
        self.assertTrue(pet.scroll_action.isEnabled())
        self.assertTrue(pet.scroll_action.isChecked())
        self.assertFalse(pet.play_action.isEnabled())
        pet.scroll_action.trigger()
        self.assertFalse(window.scroll_cb.isChecked())
        window.typing_cb.click()
        self.assertFalse(pet.typing_action.isChecked())
        self.assertFalse(app.load_settings()["react_to_scroll"])

    def face_point(self, dx, dy):
        pet = self.pet
        row, index = pet.sheet_pose("IDLE")
        hx, hy = pet.atlas[1]["animations"][row]["head"][index]
        scale = pet.scale_factor/2
        return app.QPoint(pet.width()//2 + round((hx+dx-40)*scale),
                          pet.height()//2 + round((hy+dy-44)*scale))

    def test_rubs_follow_head_and_release(self):
        pet = self.pet
        for key in ("nyx", "billy"):
            for size in (2, 3, 4):
                for row, y in (("RUB", 9), ("CHIN", 31)):
                    pet.character_actions[key].trigger()
                    pet.scale_factor = size
                    with patch.object(app.QCursor, "pos") as cursor:
                        for x in (-7, -2, 3, 7):
                            cursor.return_value = pet.mapToGlobal(self.face_point(x, y))
                            pet.update_animation()
                            self.assertIsNone(pet.touch.action)
                        cursor.return_value = pet.mapToGlobal(self.face_point(-3, y))
                        pet.update_animation()
                        self.assertEqual(pet.sheet_action, row)
                        for tick in range(110):
                            cursor.return_value = pet.mapToGlobal(
                                self.face_point(6 if tick % 10 < 5 else -6, y))
                            pet.update_animation()
                        self.assertEqual(pet.sprite_state, row)
                        self.assertTrue(8 <= pet.touch.frame < 16)
                        self.assertFalse(pet.grab().isNull())
                        for _ in range(84):
                            pet.update_animation()
                        self.assertIsNone(pet.touch.action)
                        self.assertEqual(pet.state, "IDLE")

    def test_nose_boop_and_interruptions(self):
        pet = self.pet
        left = app.Qt.MouseButton.LeftButton
        for key, y in (("nyx", 25), ("billy", 22)):
            pet.character_actions[key].trigger()
            for size in (2, 3, 4):
                pet.scale_factor = size
                QTest.mouseClick(pet, left, pos=self.face_point(0, y))
                self.assertEqual(pet.sheet_action, "BOOP")
                pet.on_typing_activity()
                self.assertIsNone(pet.touch.action)
                pet.is_typing = False
                pet.typing_timer = 0
            point = self.face_point(0, y)
            QTest.mousePress(pet, left, pos=point)
            QTest.mouseMove(pet, point+app.QPoint(10, 0))
            self.assertEqual(pet.state, "DRAGGED")
            with patch.object(pet, "settle_position") as settle, patch.object(pet.detector, "find") as find:
                QTest.mouseRelease(pet, left, app.Qt.KeyboardModifier.ShiftModifier, pos=point)
                find.assert_not_called()
                settle.assert_called_once()
            self.assertIsNone(pet.touch.action)
            self.assertEqual(pet.state, "IDLE")
        pet.landing_cushion_frames = 0
        pet.pet_action.trigger()
        self.assertFalse(self.window.pet_cb.isChecked())
        self.assertFalse(app.load_settings()["sprite_petting"])
        QTest.mouseClick(pet, left, pos=self.face_point(0, 22))
        self.assertEqual(pet.state, "PURRING")
        self.assertIsNone(pet.touch.action)

    def test_animation_clock(self):
        pet = self.pet
        pet.last_step_ns = 0
        pet.on_typing_activity()
        with patch.object(app.time, "monotonic_ns", side_effect=[
                20_100_000, 39_900_000, 101_000_000, 500_000_000_000]):
            for expected in (1, 2, 5, 10):
                pet.animate()
                self.assertEqual(pet.tick_count, expected)
                self.assertEqual(pet.typing_timer, 24 - expected)
        self.assertEqual(pet.last_step_ns, 500_000_000_000)

    def test_wardrobe_profiles_and_slots(self):
        pet, panel = self.pet, self.window.dresser
        panel.options["hat"]["frog"].click()
        pet.style_actions["neck"]["scarf"].trigger()
        pet.style_actions["accent"]["mint"].trigger()
        panel.options["coat"][1].click()
        first = dict(hat="frog", neck="scarf", accent="mint", coat="dusk")
        self.assertEqual(pet.outfit, first)
        panel.slots[0].click()
        panel.options["neck"]["bell"].click()
        panel.save_actions[1].trigger()
        panel.reset.click()
        self.assertEqual(pet.outfit["coat"], "original")
        panel.slots[0].click()
        self.assertEqual(pet.outfit, first)
        pet.character_actions["billy"].trigger()
        self.assertEqual(pet.outfit["hat"], "none")
        panel.options["hat"]["beret"].click()
        panel.options["coat"][3].click()
        panel.slots[0].click()
        pet.generator_action.trigger()
        self.assertFalse(pet.style_menus["neck"].menuAction().isVisible())
        pet.tray_wardrobe_actions["wizard"].trigger()
        pet.sprite_mode_action.trigger()
        self.assertEqual(pet.outfit["hat"], "beret")
        restored = app.PetWidget(monitor_input=False)
        self.addCleanup(restored.deleteLater)
        self.addCleanup(restored.cleanup)
        self.assertEqual(restored.outfit["coat"], "frost")
        restored.character_actions["nyx"].trigger()
        self.assertEqual(restored.outfit, first)
        restored.settings_window.dresser.slots[1].click()
        self.assertEqual(restored.outfit["neck"], "bell")
        restored.settings_window.dresser.clear_actions[0].trigger()
        self.assertIsNone(app.load_settings()["outfits"]["nyx"]["slots"][0])
        self.assertEqual(app.load_settings()["outfits"]["billy"]["slots"][0]["hat"], "beret")

    def test_sleep_repaint_and_wake(self):
        pet = self.pet
        pet.state = "SLEEPING"
        with patch.object(pet, "update") as update:
            for _ in range(5):
                pet.update_animation()
            update.assert_called_once()
            self.assertGreater(pet.anim_timer.interval(), 20)
            pet.pending.append("Still visible")
            pet.update_animation()
            self.assertEqual(update.call_count, 2)
        pet.on_typing_activity()
        self.assertEqual(pet.anim_timer.interval(), 20)
        self.assertTrue(pet.is_typing)

    def test_bounded_frame_and_preview_cache(self):
        pet = self.pet
        for frame in range(12):
            for direction in range(9):
                pet.sheet_frame("IDLE", frame, direction)
        self.assertLessEqual(len(pet.sheet_cache), 32)
        self.window.show()
        self.qt.processEvents()
        self.window.refresh_scene()
        with patch.object(app, "preview_scene", wraps=app.preview_scene) as render:
            self.window.refresh_scene()
            render.assert_not_called()
            self.window.character_buttons["billy"].click()
            self.window.refresh_scene()
            render.assert_called_once()
        for i in range(30):
            pet._show_temp_bubble(str(i))
        self.assertEqual(len([t for t in pet.findChildren(app.QTimer)
                              if t.interval() == 5500]), 1)

    def test_desktop_and_timers(self):
        pet, window = self.pet, self.window
        pet.pin_action.trigger()
        self.assertFalse(window.pin_cb.isChecked())
        window.mute_cb.click()
        self.assertTrue(pet.mute_action.isChecked())
        self.assertTrue(app.load_settings()["mute_alerts"])
        with patch("winsound.PlaySound") as sound:
            pet.play_alarm_sound()
            sound.assert_not_called()
            pet.mute_action.trigger()
            pet.play_alarm_sound()
            sound.assert_called_once()
        self.assertFalse(pet.start_action.isEnabled())
        pet.pomo_action.trigger()
        self.assertTrue(window.pomo_cb.isChecked())
        window.start_button.click()
        self.assertEqual(pet.start_action.text(), "Stop session")
        pet.start_action.trigger()
        self.assertFalse(pet.pomo_active)
        with patch.object(app.QInputDialog, "getText", return_value=("Lunch", True)):
            pet.note_action.trigger()
        self.assertEqual(window.note_label.text(), "Lunch")
        window.clear_button.click()
        self.assertFalse(pet.clear_action.isEnabled())

    def test_relaunch(self):
        self.pet.generator_action.trigger()
        self.pet.play_action.trigger()
        self.window.mute_cb.click()
        self.window.pin_cb.click()
        self.pet.quiet_action.trigger()
        self.pet.cleanup()
        restored = app.PetWidget()
        self.addCleanup(restored.deleteLater)
        self.assertTrue(restored.generator_action.isChecked())
        self.assertTrue(restored.settings_window.mute_cb.isChecked())
        self.assertFalse(restored.scroll_action.isEnabled())
        self.assertFalse(restored.settings_window.pin_cb.isChecked())
        self.assertFalse(restored.quiet_action.isChecked())

    def test_keyboard(self):
        window = self.window
        window.open_settings()
        self.qt.processEvents()
        key = app.Qt.Key
        for index, number in enumerate((key.Key_1, key.Key_2, key.Key_3, key.Key_4)):
            QTest.keyClick(window, number, app.Qt.KeyboardModifier.ControlModifier)
            self.assertEqual(window.tabs.currentIndex(), index)
            self.assertIs(window.focusWidget(), window.tabs.tabBar())
            QTest.keyClick(window.focusWidget(), key.Key_Tab)
            self.assertTrue(window.tabs.currentWidget().isAncestorOf(window.focusWidget()))
            if index == 1:
                QTest.keyClick(window.focusWidget(), key.Key_Right)
                self.assertTrue(self.pet.generator_action.isChecked())
                QTest.keyClick(window.focusWidget(), key.Key_Left)
                self.assertTrue(self.pet.sprite_mode_action.isChecked())
                QTest.keyClick(window.focusWidget(), key.Key_Tab)
                QTest.keyClick(window.focusWidget(), key.Key_Right)
                self.assertTrue(self.pet.character_actions["billy"].isChecked())
        self.assertIs(window.focusWidget(), window.pin_cb)
        QTest.keyClick(window.focusWidget(), key.Key_Space)
        self.assertFalse(self.pet.pin_action.isChecked())
        QTest.keyClick(window.focusWidget(), key.Key_Escape)
        self.assertFalse(window.isVisible())

    def schedule(self, text, minutes):
        manager = self.window.reminders
        when = datetime.now().replace(second=0, microsecond=0) + timedelta(minutes=minutes)
        manager.message.setText(text)
        manager.when.setDateTime(QDateTime(when))
        manager.save.click()
        return when

    def test_reminder_validation_and_keyboard(self):
        self.window.open_settings()
        self.qt.processEvents()
        QTest.keyClick(self.window, app.Qt.Key.Key_5, app.Qt.KeyboardModifier.ControlModifier)
        manager = self.window.reminders
        self.assertTrue(manager.isVisible())
        self.schedule("   ", 5)
        self.assertIn("message", manager.status.text())
        self.schedule("Past", -5)
        self.assertIn("future", manager.status.text())
        self.assertFalse(manager.rows)
        self.schedule("First", 5)
        manager.list.setFocus()
        QTest.keyClick(manager.list, app.Qt.Key.Key_Delete)
        self.assertFalse(manager.rows)
        manager.undo.click()
        self.assertEqual(len(manager.rows), 1)
        manager.undo.click()
        self.assertFalse(app.load_settings()["reminders"])

    def test_reminder_relaunch_edit_cancel_and_delivery(self):
        self.schedule("Later", 45)
        self.schedule("Sooner", 10)
        self.pet.cleanup()
        restored = app.PetWidget()
        self.addCleanup(restored.deleteLater)
        manager = restored.settings_window.reminders
        self.assertEqual([r["message"] for r in manager.rows], ["Sooner", "Later"])
        manager.edit.click()
        manager.message.setText("Edited")
        manager.when.setDateTime(QDateTime.currentDateTime().addSecs(3600))
        manager.save.click()
        self.assertEqual(manager.rows[-1]["message"], "Edited")
        manager.undo.click()
        self.assertEqual(manager.rows[0]["message"], "Sooner")
        manager.edit.click()
        manager.message.setText("Water")
        manager.save.click()
        manager.list.setCurrentItem(manager.list.topLevelItem(1))
        manager.cancel.click()
        self.assertEqual([r["message"] for r in app.load_settings()["reminders"]], ["Water"])
        with patch.object(restored, "play_alarm_sound") as sound:
            for _ in range(2):
                manager.deliver_due(datetime.now() + timedelta(hours=2))
            sound.assert_called_once()
        self.assertFalse(manager.rows)
        self.assertEqual(app.load_settings()["pending_alerts"], ["Water"])

    def test_duplicate_reminders_and_expiring_edit(self):
        when = self.schedule("Same", 20)
        self.schedule("Same", 20)
        manager = self.window.reminders
        first, second = manager.rows
        manager.cancel.click()
        self.assertIs(manager.rows[0], first)
        manager.undo.click()
        self.assertIs(manager.selected(), second)
        manager.edit.click()
        manager.message.setText("Draft")
        with patch.object(self.pet, "play_alarm_sound"):
            manager.deliver_due(when)
        self.assertEqual(self.pet.pending, ["Same", "Same"])
        self.assertFalse(manager.undo.isEnabled())
        self.assertIsNone(manager.editing)
        self.assertEqual(manager.message.text(), "Draft")


if __name__ == "__main__":
    unittest.main()
