"""Exercise both real sheets, every gaze variant and renderer transitions."""
from hashlib import sha256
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
        assert len({a["row"] for a in data["animations"].values()}) == 26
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
    assert count == 1192


def check_motion(pet, character):
    pet.settings_window.character_buttons[character].click()
    anim = pet.atlas[1]["animations"]
    # Both ends of the reversible pose must join the original artwork exactly.
    for i, name in ((0, "IDLE"), (23, "SLEEPING")):
        assert pet.sheet_frame("SETTLE", i, 4).toImage() == pet.sheet_frame(name, 0, 4).toImage()
    # The breath must loop cleanly, with planted paws and no cursor tracking.
    rest = pet.sheet_frame("SLEEPING", 0, 4).toImage()
    assert pet.sheet_frame("SLEEPING", 23, 4).toImage() == rest
    assert pet.sheet_frame("SLEEPING", 12, 4).toImage() != rest
    for row in ("SETTLE", "SLEEPING", "DREAM"):
        for index, eyes in enumerate(anim[row]["eyes"]):
            if row != "SETTLE":
                assert eyes is None
            frame = pet.sheet_frame(row, index, 4).toImage()
            assert any(frame.pixelColor(x, 75).alpha() for x in range(frame.width()))
            assert not any(frame.pixelColor(x, y).alpha()
                           for y in range(76, frame.height()) for x in range(frame.width()))
    assert anim["PERCH"]["loop"]
    for index in (0, 23):
        assert pet.sheet_frame("PERCH", index, 4).toImage() == pet.sheet_frame("IDLE", 0, 4).toImage()
    for row in (*app.FaceTouch.ROWS, "TILT", "BLINK", "EAR_FLICK", "LOAF", "SNEEZE", "DREAM",
                pet.behavior.profile.signature):
        base = "SLEEPING" if row == "DREAM" else "IDLE"
        rest = pet.sheet_frame(base, 0, 4).toImage()
        assert not anim[row]["loop"]
        for index in (0, 23):
            assert pet.sheet_frame(row, index, 4).toImage() == rest, (character, row, index)
    if character == "billy":
        rest = pet.sheet_frame("IDLE", 0, 4).toImage()
        rgba = rest.convertToFormat(rest.Format.Format_RGBA8888)
        digest = sha256(rgba.constBits().asstring(rgba.sizeInBytes())).hexdigest()
        # Original Billy, before the animation pass.
        assert digest == "33a5a0631eb3ddd33bcccc6de92323cb81130c5c223dea1d5362ca4eac46f217"
        for row in ("WAVE", "YAWN", "GROOM", "STRETCHING", "LAND", "KEYS_OUT"):
            last = len(anim[row]["head"]) - 1
            assert pet.sheet_frame(row, last, 4).toImage() == rest, row
        assert anim["VIBING"]["head"] == anim["TYPING_MUSIC"]["head"]
    heights = [y for x, y in anim["SETTLE"]["head"]]
    assert all(0 <= b-a <= 3 for a, b in zip(heights, heights[1:]))
    for ticks in (21, 52):
        pet.idle_time = pet.SLEEP_THRESHOLD
        pet.update_logic()
        for _ in range(ticks):
            pet.update_animation()
        before = pet.sheet_pose("SLEEPING")
        pet.on_input_activity()
        after = pet.sheet_pose("IDLE")
        assert after == (before if ticks < 48 else ("SETTLE", 23))
        for _ in range(24):
            pet.update_animation()
        assert pet.state == "IDLE" and pet.sleep_progress is None

    pet.state = "SLEEPING"
    pet.sheet_pose("SLEEPING")
    pet.tick_count += 4*sum(anim["SLEEPING"]["durationsMs"])//20
    assert pet.sheet_pose("SLEEPING") == ("DREAM", 0)
    pet.tick_count += 96
    assert pet.sheet_pose("SLEEPING") == ("DREAM", 12)
    pet.grab()
    pet.on_input_activity()
    assert pet.sheet_pose("IDLE") == ("SETTLE", 23)
    for _ in range(24):
        pet.update_animation()

    pet.is_listening_to_music = True
    pet.active_app_state = "VIBING"
    pet.sheet_pose("VIBING")
    start = pet.sprite_start
    for stroke in range(6):
        for _ in range(5):
            pet.update_animation()
        pet.on_typing_activity()
        name, frame = pet.sheet_pose("TYPING")
        assert name == "TYPING_MUSIC" and pet.sprite_start == start
        assert frame == ((pet.tick_count - start) // 3) % 24
        if stroke == 0:
            assert pet.hand_pose(name) == ("KEYS_OUT", 5)
            for _ in range(2):
                pet.update_animation()
        hands = pet.hand_pose(name)
        assert hands == ("TYPING", pet.sprite_paw * 6)
        original = pet.sheet_frame(name, frame, 4)
        strike = pet.sheet_frame(name, frame, 4, hands)
        assert original.copy(0, 0, 80, 47).toImage() == strike.copy(0, 0, 80, 47).toImage()
    for tick in range(24):
        pet.update_animation()
        if 15 <= tick < 23:
            assert pet.hand_pose("TYPING_MUSIC") == ("KEYS_OUT", tick-15)
    assert pet.sheet_pose("VIBING")[0] == "VIBING" and pet.sprite_start == start
    pet.active_app_state = ""
    pet.is_listening_to_music = False
    pet.landing_cushion_frames = 12
    for index in range(12):
        assert pet.sheet_pose("IDLE") == ("LAND", index)
        pet.update_animation()
    assert pet.sheet_pose("IDLE")[0] == "IDLE"


def check_actions(pet):
    for key in app.SPRITE_CHARACTERS:
        pet.settings_window.character_buttons[key].click()
        brain = pet.behavior
        center = pet.mapToGlobal(app.QPoint(pet.width()//2, pet.height()//2))
        with patch.object(app.QCursor, "pos", return_value=center):
            pet.update_animation()
            assert pet.sheet_action is None
            pet.tick_count += brain.profile.greeting_delay
            pet.update_animation()
            assert pet.sheet_action == "WAVE"
            pet.on_typing_activity()
            assert pet.sheet_action is None
            pet.update_animation()
            assert pet.sprite_state == "TYPING"
            pet.is_typing = False
            pet.typing_timer = 0

        with patch.object(app.QCursor, "pos", return_value=center + app.QPoint(400, 0)):
            for blocker in ("focus", "media", "scroll", "pet", "drag", "stretch", "sleep"):
                pet.update_animation()
                assert brain.due > pet.tick_count
                pet.tick_count = brain.due
                pet.present_animation()
                assert pet.sheet_action in app.gestures(key)
                assert pet.sprite_state == pet.sheet_action
                if blocker == "focus":
                    pet.pomo_active = True
                    pet.pomo_mode = "focus"
                elif blocker == "media":
                    pet.active_app_state = "VIBING"
                elif blocker == "scroll":
                    pet.on_wheel(1)
                elif blocker == "pet":
                    pet.start_purring()
                elif blocker == "stretch":
                    pet.trigger_stretch()
                else:
                    pet.state = {"drag": "DRAGGED",
                                 "sleep": "SLEEPING"}[blocker]
                pet.update_animation()
                assert pet.sheet_action is None and brain.due is None, (blocker, pet.state, brain.due)
                pet.tick_count += 2000
                pet.present_animation()
                assert pet.sheet_action is None
                pet.pomo_active = False
                pet.active_app_state = ""
                pet.play = app.ParticlePlay()
                pet._purr_timer.stop()
                pet.reset_to_idle()
                pet.state = "IDLE"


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
            for character in app.SPRITE_CHARACTERS:
                check_motion(pet, character)
            with patch.object(app, "RESOURCE_DIR", folder):
                assert app.PetWidget.load_atlas() is None
        finally:
            pet.cleanup()
            pet.tray_icon.hide()
    print("1192 frames, gaze, transitions and both renderers passed")
