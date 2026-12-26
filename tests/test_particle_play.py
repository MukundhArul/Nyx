"""Run with python tests/test_particle_play.py [optional-preview.png]."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


def check():
    pet = app.PetWidget()
    pet.anim_timer.stop()
    pet.logic_timer.stop()
    win = pet.settings_window
    win.show()
    app.QApplication.processEvents()
    assert win.preview_timer.isActive() and not win.scene.pixmap().isNull()
    for tab in range(win.tabs.count()):
        win.tabs.setCurrentIndex(tab)
        assert not win.grab().isNull()
    win.hide()
    assert not win.preview_timer.isActive()
    for key in app.SPRITE_CHARACTERS:
        win.character_buttons[key].click()
        if key == "toothless":
            # Intentional gestures and drifting particles are excluded.
            for pose in ("IDLE", "WATCHING", "DRAGGED", "STRETCHING", "YAWN"):
                for i in range(12):
                    frame = pet.sheet_frame(pose, i, 4).toImage()
                    assert frame == frame.mirrored(True, False), (pose, i)
        pet.monitor.wheel_activity.emit(-2)
        for _ in range(12):
            pet.update_animation()
        assert pet.play.feed == 12 and pet.play.roll and not pet.sheet_action
        assert not pet.grab().isNull()
        pet.on_wheel(1)
        for _ in range(6):
            pet.update_animation()
        assert pet.play.feed == 6
        pet.on_typing_activity()
        pet.update_animation()
        assert not pet.play.roll
        pet.is_typing = False
        pet.typing_timer = 0
    win.scroll_cb.click()
    pet.on_wheel(1)
    assert not pet.play.roll and not app.load_settings()["react_to_scroll"]
    win.scroll_cb.click()
    pet.settings_window.character_buttons["billy"].click()
    assert pet.atlas and app.load_settings()["sprite_character"] == "billy"
    for name, animation in pet.atlas[1]["animations"].items():
        for index, eye_row in enumerate(animation["eyes"]):
            variants = set()
            for direction in range(9):
                frame = pet.sheet_frame(name, index, direction).toImage()
                variants.add(frame.constBits().asstring(frame.sizeInBytes()))
            assert len(variants) == (1 if eye_row is None else 9), (name, index)
    for character in (*app.SPRITE_CHARACTERS, "particles"):
        if character == "particles":
            pet.settings_window.generator_button.click()
        else:
            pet.settings_window.set_character(character)
        for scale in (2, 3, 4):
            pet.scale_factor = scale
            for state in ("IDLE", "SLEEPING", "DRAGGED", "TYPING", "STRETCHING", "VIBING"):
                pet.state = state
                pet.settings_window.set_accessory("none")
                bare = pet.grab().toImage()
                for key, hat in app.ACCESSORIES.items():
                    if key == "none":
                        continue
                    assert len(set(map(len, hat["sprite"]))) == 1
                    assert set("".join(hat["sprite"])) <= set(hat["colors"]) | {"."}
                    pet.settings_window.set_accessory(key)
                    visible = pet.grab().toImage() != bare
                    assert visible == (state in ("IDLE", "SLEEPING", "DRAGGED")), (character, state, key)
    pet.state = "IDLE"
    for key, action in pet.tray_wardrobe_actions.items():
        action.trigger()
        assert action.isChecked() and app.load_settings()["accessory"] == key
        assert not pet.grab().isNull()
    pet.settings_window.set_accessory("none")
    pet.tray_coat_actions["ginger"].trigger()
    assert app.load_settings()["matrix_r"] == app.COAT_PRESETS["ginger"]["r"]
    pet.keystroke_times = [i / 5 for i in range(6)]
    pet.update_typing_speed(1)
    assert pet.current_wpm == 0
    pet.update_typing_speed(1.2)
    assert pet.current_wpm == 60
    pet.update_typing_speed(5)
    assert not pet.keystroke_times and pet.current_wpm == 0
    pet.scale_factor = 4
    preview = app.QPixmap(7*180, 3*210)
    preview.fill(app.QColor("#52627c"))
    brush = app.QPainter(preview)

    def capture(col, row):
        brush.drawPixmap(180 * col, 210 * row, pet.grab().copy(160, 100, 180, 210))
    def move(x, y):
        cursor = pet.mapToGlobal(app.QPoint(250 + (x - 16)*4, 220 + (y - 16)*4))
        with patch.object(app.QCursor, "pos", return_value=cursor):
            pet.update_animation()

    for row, coat in enumerate(("black", "ginger", "calico")):
        pet.settings_window.set_coat_preset(coat)
        pet.play = app.ParticlePlay()
        for x in (44, -12, 38, -8):
            move(x, 17)
            assert abs(pet.cat.head_x) < 1 and abs(pet.cat.head_y) < 2
        for col, state in enumerate(("IDLE", "VIBING", "TYPING", "SLEEPING", "STRETCHING")):
            pet.state = state
            pet.is_listening_to_music = state in ("VIBING", "TYPING")
            pet.stretch_start = pet.tick_count
            for _ in range(32):
                move(16, 10)
            capture(col, row)
        pet.state = "IDLE"
        for _ in range(28):
            move(16, 10)
        pet.monitor.wheel_activity.emit(-2)
        for _ in range(12):
            move(10, 17)
        assert pet.play.feed == 12
        capture(5, row)
        pet.monitor.wheel_activity.emit(1)
        for _ in range(6):
            move(10, 17)
        assert pet.play.feed == 6 and pet.play.roll > 0
        for _ in range(56):
            move(10, 17)
        assert not pet.play.roll
        for x in range(6, 21):
            move(x, 5)
        assert pet.is_petting and pet.hearts
        for _ in range(12):
            move(16, 10)
        capture(6, row)
        pet.reset_to_idle()
    brush.end()
    if len(sys.argv) == 2:
        assert preview.save(sys.argv[1])
    for scale in (2, 3, 4):
        pet.scale_factor = scale
        for coat in app.COAT_PRESETS:
            pet.settings_window.set_coat_preset(coat)
            for name in app.SHEET_GRIDS:
                pet.state = name
                pet.stretch_start = pet.tick_count
                pet.is_listening_to_music = name in ("TYPING_MUSIC", "VIBING")
                for _ in range(25):
                    pet.update_animation()
                frame = pet.grab().toImage()
                assert not frame.isNull()
                if coat == "black":
                    # Across the neck, the dark coat must be continuous at every scale.
                    x = 250 + round(pet.cat.head_x * scale)
                    y = 220 + round(pet.cat.floor * scale) + round(pet.cat.head_y * scale)
                    for offset in range(-scale, 2 * scale):
                        color = frame.pixelColor(x, y + offset)
                        assert color.alpha() == 255 and color.lightness() < 60, (scale, name, offset)
                assert abs(pet.cat.head_x) < 4
    pet.state = "IDLE"
    pet.is_listening_to_music = False
    for state in ("DRAGGED", "STRETCHING", "TYPING"):
        pet.on_wheel(1)
        assert pet.play.roll
        pet.state = state
        pet.update_animation()
        assert not pet.play.roll
        pet.state = "IDLE"
    pet.play_action.trigger()
    pet.on_wheel(1)
    assert not pet.play.roll and not app.load_settings()["particle_play"]
    pet.play_action.trigger()
    pet.on_wheel(1)
    pet.settings_window.sheet_button.click()
    assert not pet.play.roll and not pet.play_action.isEnabled()
    print("Particle play checks passed")


if __name__ == "__main__":
    qt = app.QApplication([])
    with (tempfile.TemporaryDirectory() as tmp, patch.object(app.MonitorThread, "start"),
          patch.object(app.PetWidget, "apply_window_flags")):
        app.SETTINGS_FILE = os.path.join(tmp, "settings.json")
        check()
