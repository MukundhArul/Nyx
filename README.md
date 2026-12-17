# Nyx

A pixel-art desktop companion for Windows. Choose a black cat, Toothless, or the Knight. They follow your cursor, react to typing and music, and keep you company during focus sessions.

[Quick start](#quick-start) · [Companions](#companions) · [Knight moves](#knight-moves) · [Controls](#controls) · [Build from source](#build-from-source) · [Sprite sheets](#sprite-sheets)

## What's new

- Switch between **Nyx**, **Toothless**, and **Hollow Knight** in **Settings → Appearance**. The live preview changes with your selection.
- Toothless opens his wings when you drag him. The Knight plays a lute during music, studies a map during videos, and rests on a bench when you step away.
- The **Knight moves** menu lets you play all 15 Knight animations on demand, including three special abilities.

![The Knight playing a lute, resting by a lantern, spreading wings and performing special moves](sprites/knight-preview.gif)

## Quick start

1. Download a Windows build from [GitHub Releases](https://github.com/MukundhArul/Nyx/releases) and run the executable from a writable folder. For the latest features, [run the current source](#build-from-source) if the release predates the companion picker.
2. Right-click the companion or its system tray icon and choose **Settings… → Appearance → Sprite Sheet**.
3. Pick a character under **Companion**. Try moving the pointer close, typing a few words, or dragging the character.

Nyx saves your choices in `settings.json` beside the executable or `app.py`. The checked-in configuration selects the Knight. A new installation without a settings file starts with Nyx in Sprite Sheet mode.

## Companions

### Nyx

![Nyx following the pointer, yawning, grooming, waving and listening to music](sprites/preview.gif)

Move the pointer near the resting cat for a wave. Move away and wait six seconds before trying again. During longer idle periods, Nyx alternates between washing a paw and yawning.

### Toothless

![Toothless typing, napping, opening his wings and reacting to music](sprites/toothless-preview.gif)

Toothless shares Nyx’s 12 animation triggers. His ears flick, his wings unfold during stretches, and he flaps them when you pick him up. Try typing while music is playing to see the combined animation.

### Hollow Knight

Right-click the Knight and open **Knight moves** to play any move once. The companion returns to its current activity afterward. The three menu-exclusive moves appear in the last three positions of the [Knight preview](sprites/knight-preview.gif).

## Knight moves

| Desktop activity | Knight animation |
|---|---|
| Idle | Windswept vigil, Charm orbit, Dream lantern |
| Pointer approaches | Courtly bow |
| Click to pet | Soul focus |
| Typing | Nail on keys |
| Music | Lute serenade |
| Typing with music | Bell duet |
| Watching video | Cartographer |
| Dragging | Monarch wings |
| Stretch reminder or **Stretch Nyx** | Cyclone slash |
| Inactivity | Lantern bench |

| Menu-exclusive move | What to look for |
|---|---|
| **Shade dash** | The mask darkens and leaves a trail of shadows. |
| **Crystal heart** | Violet crystals rise around the Knight before a burst of speed. |
| **Howling wraiths** | Spectral faces rise on both sides of the cloak. |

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

**Sprite Sheet** uses hand-drawn pixel frames and nine gaze positions, including a centered look. The Knight’s mask moves its eye sockets together. Closed eyes and foreground effects take priority over gaze. Hats hide during typing, music, and stretching, and remain hidden on the Knight.

**Particle Generator** draws the original cat from pixel matrices with live effects. Select this mode for the seven cat coats — Black, Slate, Navy, Espresso, Tuxedo, Ginger, and Calico. Switching back restores your sprite character.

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

The following commands create `dist\Nyx_Knight.exe` with all three companions. The PNG and JSON files are required at runtime. The preview GIFs and sprite generators are optional.

```powershell
.\venv\Scripts\python.exe -m pip install pyinstaller
.\venv\Scripts\python.exe -m PyInstaller --onefile --windowed --name Nyx_Knight `
  --icon=cat.ico --add-data "cat.ico;." `
  --add-data "sprites/nyx.png;sprites" --add-data "sprites/nyx.json;sprites" `
  --add-data "sprites/toothless.png;sprites" --add-data "sprites/toothless.json;sprites" `
  --add-data "sprites/knight.png;sprites" --add-data "sprites/knight.json;sprites" app.py
```

## Sprite sheets

Each row holds one animation with 12 transparent **80 × 80** frames. Its JSON entry defines frame durations in milliseconds, head positions, and eye offsets. All characters share the same floor anchor. Nyx uses another available sheet if the selected sheet is unavailable, then falls back to Particle Generator if no valid sheets remain.

| Character | Animations | Frames | Assets | Regenerate with Node.js 22.15+ |
|---|---:|---:|---|---|
| Nyx | 12 | 144 | [Sheet](sprites/nyx.png) · [Metadata](sprites/nyx.json) · [Poses](sprites/poses.png) | `node sprites/draw.cjs` |
| Toothless | 12 | 144 | [Sheet](sprites/toothless.png) · [Metadata](sprites/toothless.json) · [Poses](sprites/toothless-poses.png) | `node sprites/draw.cjs --toothless` |
| Hollow Knight | 15 | 180 | [Sheet](sprites/knight.png) · [Metadata](sprites/knight.json) · [Poses](sprites/knight-poses.png) | `node sprites/draw.cjs --knight` |

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. [toothless.cjs](sprites/toothless.cjs) and [knight.cjs](sprites/knight.cjs) define the other characters. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` updates animation and drag physics every 20 milliseconds and checks timers once a second. The sprite renderer draws gaze tiles before scaling so the eyes stay on the pixel grid. Reminder bubbles and timers work with either renderer.

## License and credits

Nyx’s source code is licensed under the MIT License.

The Hollow Knight sprite adapts the pixel-art reference credited to **olliejamie**. Hollow Knight and Toothless are fan-made companion adaptations. The original characters belong to their respective creators.
