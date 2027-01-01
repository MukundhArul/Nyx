"""Exercise both real sheets, every gaze variant and renderer transitions."""
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


def check_frames(pet):
    count = 0
    win = pet.settings_window
    assert set(pet.atlases) == {"nyx", "billy"}
    assert all(pet.atlases.values()), "Missing or invalid sprite sheet"
    first = pet.sheet_frame("IDLE", 0, 4).toImage()
    for key in ("billy", "nyx", "billy"):
        win.character_buttons[key].click()
        assert pet.atlas is pet.atlases[key]
        assert app.load_settings()["sprite_character"] == key
        assert (pet.sheet_frame("IDLE", 0, 4).toImage() == first) == (key == "nyx")

    for key, button in win.character_buttons.items():
        button.click()
        data = pet.atlas[1]
        assert data["image"] == key + ".png"
        assert len({a["row"] for a in data["animations"].values()}) == 12
        for name, anim in data["animations"].items():
            for index, top in enumerate(anim["eyes"]):
                variants = set()
                for direction in range(9):
                    x, y = (direction % 3 - 1) * 120, (direction // 3 - 1) * 120
                    assert pet.gaze_direction(x, y) == direction
                    image = pet.sheet_frame(name, index, direction).toImage()
                    assert image.width() == image.height() == 80
                    pixels = image.constBits().asstring(image.sizeInBytes())
                    assert any(pixels[3::4]), (key, name, index, "transparent frame")
                    variants.add(pixels)
                assert len(variants) == (1 if top is None else 9), (key, name, index)
                count += 1
    assert count == 288


def check_actions(pet):
    pet.sheet_wave_ready = True
    pet.sheet_wave_after = 0
    with patch.object(app.QCursor, "pos", return_value=pet.mapToGlobal(app.QPoint(235, 208))):
        pet.update_animation()
        assert pet.sheet_action == "WAVE"
        pet.on_typing_activity()
        pet.update_animation()
        assert pet.sheet_action is None
        pet.is_typing = False
        pet.typing_timer = 0
        for action in ("GROOM", "YAWN"):
            pet.update_animation()
            pet.tick_count += 500
            pet.update_animation()
            assert pet.sheet_action == action
            pet.grab()
            assert pet.sprite_state == action
            pet.tick_count += 105
            pet.update_animation()
            assert pet.sheet_action is None


def check_modes(pet):
    win = pet.settings_window
    for button, mode in ((win.generator_button, "particles"), (win.sheet_button, "sheet")):
        button.click()
        assert app.load_settings()["render_mode"] == mode
        assert pet.uses_sheet() == (mode == "sheet")
        assert win.pose_preview.isHidden() == (mode == "particles")
        assert all(b.isHidden() == (mode == "sheet") for b, _, _ in win.preset_buttons)
        assert not win.grab().isNull()
        for name in app.SHEET_GRIDS:
            pet.state = "TYPING" if name == "TYPING_MUSIC" else name
            pet.is_listening_to_music = name in ("VIBING", "TYPING_MUSIC")
            for factor in (2, 3, 4):
                pet.scale_factor = factor
                for _ in range(12):
                    pet.tick_count += 6
                    assert not pet.grab().isNull()
                    if mode == "sheet":
                        assert pet.sprite_state == name
        pet.state = "IDLE"
        pet.is_listening_to_music = False
        pet.on_typing_activity()
        for _ in range(30):
            pet.update_animation()
            assert not pet.grab().isNull()


if __name__ == "__main__":
    qt = app.QApplication([])
    with tempfile.TemporaryDirectory() as folder, patch.object(app.PetWidget, "apply_window_flags"):
        app.SETTINGS_FILE = str(Path(folder) / "settings.json")
        app.save_settings({"sprite_character": "removed", "water_interval_min": 44})
        pet = app.PetWidget(monitor_input=False)
        try:
            assert pet.settings["water_interval_min"] == 44
            assert pet.settings_window.character_buttons["nyx"].isChecked()
            check_frames(pet)
            check_actions(pet)
            check_modes(pet)
            with patch.object(app, "RESOURCE_DIR", folder):
                assert app.PetWidget.load_atlas() is None
        finally:
            pet.cleanup()
            pet.tray_icon.hide()
    print("288 frames, gaze, transitions and both renderers passed")
