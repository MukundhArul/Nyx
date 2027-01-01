# Nyx

A pixel-art desktop companion for Windows. Choose Nyx the black cat or Billy the orange tabby. Both cats follow your cursor, react to typing and music, and keep you company during focus sessions.

[Quick start](#quick-start) · [Settings](#settings) · [Companions](#companions) · [Scroll reactions](#scroll-reactions) · [Controls](#controls) · [Build from source](#build-from-source) · [Sprite sheets](#sprite-sheets)

## Quick start

1. [Download Nyx.exe for Windows x64 (v1.8.0)](https://github.com/MukundhArul/Nyx/releases/download/v1.8.0/Nyx.exe) and run it. No Python installation is needed.
2. Right-click the companion or its system tray icon and choose **Settings… → Appearance → Sprite Sheet**.
3. Select **Nyx** or **Billy** under **Companion**. The preview updates immediately. Try moving the pointer close, typing a few words, or dragging the character.

**Upgrading from v1.7.0 or earlier** — Quit Nyx from the tray. Those releases keep `settings.json` beside the executable. Keep that file there for the first launch of v1.8.0 so Nyx can import it. If you run from source, back up your old settings before updating the repository.

**Profile storage** — Settings now live in `%LOCALAPPDATA%\Nyx` and follow you across executable replacements. Select **Open settings folder** to find them. Nyx keeps a backup and can restore a pinned note or active Pomodoro session after a crash. See the [storage and portable mode guide](POLISH.md#third-pass--storage-upgrades-and-recovery) for migration and recovery details.

## Settings

The settings window shows your companion beside a moonlit lake. The preview follows the desktop animation and updates as you change size, coat, character or hat. Changes save automatically.

![Nyx beside a moonlit lake with the Appearance tab open](sprites/settings.png)

- **Appearance** lets you switch renderers, choose a companion or coat, and set the desktop size. You can turn typing and scroll reactions on or off independently.
- **Wardrobe** shows the actual pixel art for each hat. Select **None** to remove it.
- **Timers** lets you try a stretch, set water and stretch intervals, configure Pomodoro sessions, and schedule a reminder.

The **Desktop** tab controls always on top, fullscreen hiding, distraction-free mode, returning to the main screen, pinned messages and muting sounds. Start and stop focus sessions under **Timers**. Changes appear immediately in the companion's right-click menu and tray.

Use **Ctrl+1** for Wardrobe, **Ctrl+2** for Appearance, **Ctrl+3** for Timers, **Ctrl+4** for Desktop and **Ctrl+5** for Reminders. Move with **Tab** or **Shift+Tab**, use arrow keys to switch renderers and companions, press **Space** to select and **Esc** to close Settings.

### Reminders

Open **Settings → Reminders** or choose **Manage reminders** from the tray or Timers. Enter a message and a future date and time using your local clock. Select **Add reminder** to save it. Upcoming reminders appear in chronological order.

- Select an entry and choose **Edit** or press **Enter**. The original schedule stays active until you save. **Discard** leaves it unchanged.
- Choose **Cancel reminder** or press **Delete** in the list. **Undo** reverses additions, edits and cancellations in this session. You can also press **Ctrl+Z** while the list has focus.
- Scheduled reminders survive restarts. If Nyx was closed at the scheduled time, the alert appears when you return. Undoing a cancellation after the scheduled time also queues the alert.

## Companions

### Nyx

![Nyx following the pointer, yawning, grooming, waving and listening to music](sprites/preview.gif)

Move the pointer near the resting cat for a wave. Move away and wait six seconds before trying again. During longer idle periods, Nyx alternates between washing a paw and yawning.

### Billy

![Billy the orange tabby waving, typing, sleeping and wearing headphones](sprites/billy-preview.gif)

Billy has a keycap coat, orange stripes and dark sunglasses. Watch the reflections follow your cursor. He puts the shades away when he purrs, grooms, yawns or sleeps. Try typing while music plays to see him tap the keys in his violet headphones.

## Wardrobe

Right-click your companion and open **Wardrobe**. Pick the **Golden Crown** with a turquoise jewel, the violet **Wizard Hat** with a gold star, or the striped **Party Hat**. Choose **None** to take it off.

![Golden crown, wizard hat and party hat on Nyx, Billy and the particle cat](sprites/wardrobe.png)

From top to bottom, the rows show Nyx, Billy, and Nyx in Particle Generator mode. Each hat follows the head as it moves. Hats hide during typing, music, and stretching, then return automatically.

## Controls

| Action | Result |
|---|---|
| Left-click or drag | Pet the companion or move it across the desktop. |
| Right-click the companion or tray icon | Open settings, trigger a stretch, pin a message, or toggle **Always on Top**. |
| Click a track bubble | Dismiss the announcement. |
| **Settings → Appearance** | Preview your companion against a moonlit lake. Choose a renderer, companion and size, then toggle typing and scroll reactions. |
| **Settings → Wardrobe** | Equip a crown, wizard hat, or party hat. |
| **Settings → Timers** | Configure stretch and water reminders and Pomodoro intervals. |
| **Settings → Desktop** | Manage visibility, sound and pinned messages. |
| **Settings → Reminders** | Schedule, edit, cancel or undo a reminder. |
| **Exit Nyx** | Close the app and stop its input listeners. |

**Sprite Sheet** uses hand-drawn pixel frames and nine gaze positions, including a centered look. Closed eyes and foreground effects take priority over gaze.

**Particle Generator** gives Nyx round cheeks and a full belly with one continuous outline. Spring motion keeps the head, gaze, paws and body moving together. The headphones follow the ears while Nyx listens to music and types. Choose from seven coats — Black, Slate, Navy, Espresso, Tuxedo, Ginger, and Calico. Switching back restores your sprite character.

### Scroll reactions

![Nyx and Billy moving their paws as the paper unrolls and rewinds](sprites/scroll.gif)

Scroll vertically in another app to watch Nyx or Billy unroll a strip of paper. Reverse the wheel to wind it back. Typing, dragging, petting and stretching interrupt the animation. Turn it off in **Settings → Appearance → Paper roll on scroll**. In Particle Generator mode, the tray's **Particle play** option also needs to be on.

### Play with Nyx in Particle Generator mode

Choose **Settings → Appearance → Particle Generator**. Nyx follows the cursor with a small head tilt and eye movement while keeping its feet planted. Use **Particle play** in the tray menu to toggle the two gestures below. This option lives under **Tray → Reactions** and **Settings → Appearance**. Turning it off preserves your scroll preference for sprite mode.

| Gesture | Reaction |
| --- | --- |
| Rub the forehead side to side without clicking | Nyx closes its eyes and purrs with floating hearts. |
| Scroll vertically in another app | Nyx paws at a paper roll. Reverse the wheel to change the feed direction. |

Typing, dragging, sleep and stretches take priority. The gestures are inspired by [Comnyang's showcase](https://comnyang.com/en). [particle_cat.py](particle_cat.py) draws the cat and [particle_play.py](particle_play.py) handles petting and scrolling.

By default, stretch reminders run every 30 minutes and water reminders every 60 minutes. Pomodoro starts disabled and uses 25-minute focus sessions with five-minute breaks. The companion normally falls asleep after about 30 seconds of inactivity. Music and video detection can keep it awake.

## Build from source

Use 64-bit Python 3.11 on Windows. Run these commands in PowerShell.

```powershell
git clone https://github.com/MukundhArul/Nyx.git
Set-Location Nyx
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

### Test and package a Windows executable

The local checks use the same script as Windows CI. Install the build requirements once. Omit `--build` to run the tests alone.

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\venv\Scripts\python.exe -m pip check
.\venv\Scripts\python.exe tools\verify.py --build
```

A successful build writes `dist\Nyx.exe` and `dist\Nyx.exe.sha256`. The script verifies the embedded icon and sprite files, launches the executable in isolation and checks both renderers before replacing the output. A failed validation leaves the previous build in place. Always check the command's exit status.

[Windows CI](.github/workflows/windows.yml) runs for pull requests, branch pushes and manual runs. Download **Nyx-Windows-x64** from a successful run. Version tag pushes also prepare an unpublished GitHub release for review. See the [release checklist](POLISH.md#seventh-pass--windows-ci-and-release-validation).

## Sprite sheets

Each row holds one animation with 12 transparent **80 × 80** frames. Its JSON entry defines frame durations in milliseconds, head positions, and eye offsets. All characters share the same floor anchor. Nyx uses another available sheet if the selected sheet is unavailable, then falls back to Particle Generator if no valid sheets remain.

| Character | Animations | Frames | Assets | Regenerate |
|---|---:|---:|---|---|
| Nyx | 12 | 144 | [Sheet](sprites/nyx.png) · [Metadata](sprites/nyx.json) · [Poses](sprites/poses.png) | `node sprites/draw.cjs` |
| Billy | 12 | 144 | [Sheet](sprites/billy.png) · [Metadata](sprites/billy.json) | `python sprites/billy.py` (requires Pillow) |

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` advances animation and drag physics in 20 ms steps. It uses elapsed time to catch up after brief stalls, skips identical sprite frames and slows the animation timer at rest. The Settings preview reuses its last image until the companion changes. Reminders and timers run on a separate one-second clock.

Nyx keeps one decoded sprite sheet and up to 32 composed frames in memory. See the [performance measurements](POLISH.md#sixth-pass--performance-and-animation-timing) for the Windows benchmark and its limitations.

## License and credits

Nyx’s source code is licensed under the MIT License.
