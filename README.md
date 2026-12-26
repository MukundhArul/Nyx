# Nyx

A pixel-art desktop companion for Windows. Choose Nyx the black cat, Billy the orange tabby, or Toothless the dragon. They follow your cursor, react to typing and music, and keep you company during focus sessions.

[Quick start](#quick-start) · [Settings](#settings) · [Companions](#companions) · [Scroll reactions](#scroll-reactions) · [Controls](#controls) · [Build from source](#build-from-source) · [Sprite sheets](#sprite-sheets)

## Quick start

1. [Download Nyx.exe for Windows x64 (v1.7.0)](https://github.com/MukundhArul/Nyx/releases/download/v1.7.0/Nyx.exe) and run it. All three companions are included. No Python installation is needed.
2. Right-click the companion or its system tray icon and choose **Settings… → Appearance → Sprite Sheet**.
3. Select **Nyx**, **Billy**, or **Toothless** under **Companion**. The preview updates immediately. Try moving the pointer close, typing a few words, or dragging the character.

Nyx saves your choices in `settings.json` beside the executable or `app.py`. To upgrade, quit Nyx from the tray and replace the executable, keeping that file in place. A fresh Windows installation starts in Sprite Sheet mode.

## Settings

In v1.7.0, the settings window shows your companion beside a moonlit lake. The preview follows the desktop animation and updates as you change size, coat, character or hat. Changes save automatically.

![Nyx beside a moonlit lake with the Appearance tab open](sprites/settings.png)

- **Appearance** lets you switch renderers, choose a companion or coat, and set the desktop size. You can turn typing and scroll reactions on or off independently.
- **Wardrobe** shows the actual pixel art for each hat. Select **None** to remove it.
- **Timers** lets you try a stretch, set water and stretch intervals, configure Pomodoro sessions, and schedule a reminder.

## Companions

### Nyx

![Nyx following the pointer, yawning, grooming, waving and listening to music](sprites/preview.gif)

Move the pointer near the resting cat for a wave. Move away and wait six seconds before trying again. During longer idle periods, Nyx alternates between washing a paw and yawning.

### Billy

![Billy the orange tabby waving, typing, sleeping and wearing headphones](sprites/billy-preview.gif)

Billy has a keycap coat, orange stripes and dark sunglasses. Watch the reflections follow your cursor. He puts the shades away when he purrs, grooms, yawns or sleeps. Try typing while music plays to see him tap the keys in his violet headphones.

### Toothless

![Toothless typing, napping, opening his wings and reacting to music](sprites/toothless-preview.gif)

Pick up Toothless to see both wings flap together, or open **Settings → Timers → Try stretch** to watch them unfold. In v1.7.0, the wings move through intermediate poses, his feet lift together when dragged, and his head stays centered while he bobs to music.

## Wardrobe

Right-click your companion and open **Wardrobe**. Pick the **Golden Crown** with a turquoise jewel, the violet **Wizard Hat** with a gold star, or the striped **Party Hat**. Choose **None** to take it off.

![Golden crown, wizard hat and party hat on Nyx, Billy, Toothless and the particle cat](sprites/wardrobe.png)

From top to bottom, the rows show Nyx, Billy, Toothless, and Nyx in Particle Generator mode. Each hat follows the head as it moves. Hats hide during typing, music, and stretching, then return automatically.

## Controls

| Action | Result |
|---|---|
| Left-click or drag | Pet the companion or move it across the desktop. |
| Right-click the companion or tray icon | Open settings, trigger a stretch, pin a message, or toggle **Always on Top**. |
| Click a track bubble | Dismiss the announcement. |
| **Settings → Appearance** | Preview your companion against a moonlit lake. Choose a renderer, companion and size, then toggle typing and scroll reactions. |
| **Settings → Wardrobe** | Equip a crown, wizard hat, or party hat. |
| **Settings → Timers** | Configure stretch and water reminders, Pomodoro intervals, and scheduled messages. |
| **Exit Nyx** | Close the app and stop its input listeners. |

**Sprite Sheet** uses hand-drawn pixel frames and nine gaze positions, including a centered look. Closed eyes and foreground effects take priority over gaze.

**Particle Generator** gives Nyx round cheeks and a full belly with one continuous outline. Spring motion keeps the head, gaze, paws and body moving together. The headphones follow the ears while Nyx listens to music and types. Choose from seven coats — Black, Slate, Navy, Espresso, Tuxedo, Ginger, and Calico. Switching back restores your sprite character.

### Scroll reactions

![Nyx, Billy and Toothless moving their paws as the paper unrolls and rewinds](sprites/scroll.gif)

Scroll vertically in another app to watch Nyx, Billy or Toothless unroll a strip of paper. Reverse the wheel to wind it back. Typing, dragging, petting and stretching interrupt the animation. Turn it off in **Settings → Appearance → Paper roll on scroll**. In Particle Generator mode, the tray's **Particle play** option also needs to be on.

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

The following commands create `dist\Nyx_Companions.exe` with all three companions. The PNG and JSON files are required at runtime. The preview GIFs and sprite generators are optional.

```powershell
.\venv\Scripts\python.exe -m pip install pyinstaller
.\venv\Scripts\python.exe -m PyInstaller --onefile --windowed --name Nyx_Companions `
  --icon=cat.ico --add-data "cat.ico;." `
  --add-data "sprites/nyx.png;sprites" --add-data "sprites/nyx.json;sprites" `
  --add-data "sprites/billy.png;sprites" --add-data "sprites/billy.json;sprites" `
  --add-data "sprites/toothless.png;sprites" --add-data "sprites/toothless.json;sprites" app.py
```

## Sprite sheets

Each row holds one animation with 12 transparent **80 × 80** frames. Its JSON entry defines frame durations in milliseconds, head positions, and eye offsets. All characters share the same floor anchor. Nyx uses another available sheet if the selected sheet is unavailable, then falls back to Particle Generator if no valid sheets remain.

| Character | Animations | Frames | Assets | Regenerate |
|---|---:|---:|---|---|
| Nyx | 12 | 144 | [Sheet](sprites/nyx.png) · [Metadata](sprites/nyx.json) · [Poses](sprites/poses.png) | `node sprites/draw.cjs` |
| Billy | 12 | 144 | [Sheet](sprites/billy.png) · [Metadata](sprites/billy.json) | `python sprites/billy.py` (requires Pillow) |
| Toothless | 12 | 144 | [Sheet](sprites/toothless.png) · [Metadata](sprites/toothless.json) · [Poses](sprites/toothless-poses.png) | `node sprites/draw.cjs --toothless` |

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. [toothless.cjs](sprites/toothless.cjs) defines the dragon’s poses and gaze. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` updates animation and drag physics every 20 milliseconds and checks timers once a second. The sprite renderer draws gaze tiles before scaling so the eyes stay on the pixel grid. Reminder bubbles and timers work with either renderer.

## License and credits

Nyx’s source code is licensed under the MIT License.

Toothless is a fan-made companion adaptation. The original character belongs to its creators.
