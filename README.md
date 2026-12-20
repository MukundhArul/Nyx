# Nyx

A pixel-art desktop companion for Windows. Choose Nyx the black cat or Toothless the dragon. They follow your cursor, react to typing and music, and keep you company during focus sessions.

[Quick start](#quick-start) · [Companions](#companions) · [Controls](#controls) · [Build from source](#build-from-source) · [Sprite sheets](#sprite-sheets)

## Quick start

1. [Download Nyx.exe for Windows x64 (v1.5.0)](https://github.com/MukundhArul/Nyx/releases/download/v1.5.0/Nyx.exe) and run it, or [build from source](#build-from-source). The executable includes Python and both companions.
2. Right-click the companion or its system tray icon and choose **Settings… → Appearance → Sprite Sheet**.
3. Select **Nyx** or **Toothless** under **Companion**. The preview updates immediately. Try moving the pointer close, typing a few words, or dragging the character.

Nyx saves your choices in `settings.json` beside the executable or `app.py`. Nyx starts in Sprite Sheet mode by default. If your saved character is unavailable, the app selects Nyx.

## Companions

### Nyx

![Nyx following the pointer, yawning, grooming, waving and listening to music](sprites/preview.gif)

Move the pointer near the resting cat for a wave. Move away and wait six seconds before trying again. During longer idle periods, Nyx alternates between washing a paw and yawning.

### Toothless

![Toothless typing, napping, opening his wings and reacting to music](sprites/toothless-preview.gif)

Toothless shares Nyx’s 12 animation triggers. His ears flick, his wings unfold during stretches, and he flaps them when you pick him up. Try typing while music is playing to see the combined animation.

## Wardrobe in v1.5.0

Right-click your companion and open **Wardrobe**. Pick the **Golden Crown** with a turquoise jewel, the violet **Wizard Hat** with a gold star, or the striped **Party Hat**. Choose **None** to take it off.

![Golden crown, wizard hat and party hat on sprite Nyx, particle Nyx and Toothless](sprites/wardrobe.png)

The rows show Nyx in Sprite Sheet mode, Nyx in Particle Generator mode, and Toothless. Each hat follows the head as it moves. Hats hide during typing, music, and stretching, then return automatically.

## Controls

| Action | Result |
|---|---|
| Left-click or drag | Pet the companion or move it across the desktop. |
| Right-click the companion or tray icon | Open settings, trigger a stretch, pin a message, or toggle **Always on Top**. |
| Click a track bubble | Dismiss the announcement. |
| **Settings → Appearance** | Choose a renderer, companion, size, and whether to react to typing. |
| **Settings → Wardrobe** | Equip a crown, wizard hat, or party hat. |
| **Settings → Timers** | Configure stretch and water reminders, Pomodoro intervals, and scheduled messages. |
| **Exit Nyx** | Close the app and stop its input listeners. |

**Sprite Sheet** uses hand-drawn pixel frames and nine gaze positions, including a centered look. Closed eyes and foreground effects take priority over gaze.

**Particle Generator** gives Nyx round cheeks and a full belly with one continuous outline. Spring motion keeps the head, gaze, paws and body moving together. The headphones follow the ears while Nyx listens to music and types. Choose from seven coats — Black, Slate, Navy, Espresso, Tuxedo, Ginger, and Calico. Switching back restores your sprite character.

### Play with Nyx in Particle Generator mode

Choose **Settings → Appearance → Particle Generator**. Nyx follows the cursor with a small head tilt and eye movement while keeping its feet planted. Use **Particle play (pet, scroll)** in the tray menu to toggle the two gestures below. Both are enabled by default.

| Gesture | Reaction |
| --- | --- |
| Rub the forehead side to side without clicking | Nyx closes its eyes and purrs with floating hearts. |
| Scroll vertically in another app | Nyx paws at a paper roll. Reverse the wheel to change the feed direction. |

Typing, dragging, sleep and stretches take priority. The gestures are inspired by [Comnyang's showcase](https://comnyang.com/en). [particle_cat.py](particle_cat.py) draws the cat and [particle_play.py](particle_play.py) handles petting and scrolling.

By default, stretch reminders run every 30 minutes and water reminders every 60 minutes. Pomodoro starts disabled and uses 25-minute focus sessions with five-minute breaks. The companion normally falls asleep after about 30 seconds of inactivity. Music and video detection can keep it awake.

## Build from source

Use Python 3.10 or newer on Windows. Run these commands in PowerShell.

```powershell
git clone https://github.com/MukundhArul/Nyx.git
Set-Location Nyx
python -m venv venv
.\venv\Scripts\python.exe -m pip install PyQt6 pynput pygetwindow
.\venv\Scripts\python.exe app.py
```

### Package a Windows executable

The following commands create `dist\Nyx_Companions.exe` with both companions. The PNG and JSON files are required at runtime. The preview GIFs and sprite generators are optional.

```powershell
.\venv\Scripts\python.exe -m pip install pyinstaller
.\venv\Scripts\python.exe -m PyInstaller --onefile --windowed --name Nyx_Companions `
  --icon=cat.ico --add-data "cat.ico;." `
  --add-data "sprites/nyx.png;sprites" --add-data "sprites/nyx.json;sprites" `
  --add-data "sprites/toothless.png;sprites" --add-data "sprites/toothless.json;sprites" app.py
```

## Sprite sheets

Each row holds one animation with 12 transparent **80 × 80** frames. Its JSON entry defines frame durations in milliseconds, head positions, and eye offsets. All characters share the same floor anchor. Nyx uses another available sheet if the selected sheet is unavailable, then falls back to Particle Generator if no valid sheets remain.

| Character | Animations | Frames | Assets | Regenerate with Node.js 22.15+ |
|---|---:|---:|---|---|
| Nyx | 12 | 144 | [Sheet](sprites/nyx.png) · [Metadata](sprites/nyx.json) · [Poses](sprites/poses.png) | `node sprites/draw.cjs` |
| Toothless | 12 | 144 | [Sheet](sprites/toothless.png) · [Metadata](sprites/toothless.json) · [Poses](sprites/toothless-poses.png) | `node sprites/draw.cjs --toothless` |

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. [toothless.cjs](sprites/toothless.cjs) defines the dragon’s poses and gaze. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` updates animation and drag physics every 20 milliseconds and checks timers once a second. The sprite renderer draws gaze tiles before scaling so the eyes stay on the pixel grid. Reminder bubbles and timers work with either renderer.

## License and credits

Nyx’s source code is licensed under the MIT License.

Toothless is a fan-made companion adaptation. The original character belongs to its creators.
