# Nyx

A pixel-art desktop companion for Windows. Choose Nyx the black cat or Billy the orange tabby. Both cats follow your cursor, react to typing and music, and keep you company during focus sessions.

[Quick start](#quick-start) · [Settings](#settings) · [Companions](#companions) · [Petting](#interactive-petting) · [Edge sitting](#edge-sitting) · [Controls](#controls) · [Build from source](#build-from-source)

## Quick start

1. [Download Nyx.exe for Windows x64 (v1.9.0)](https://github.com/MukundhArul/Nyx/releases/download/v1.9.0/Nyx.exe) and run it. No installer or Python installation is needed.
2. Right-click the companion or its system tray icon and choose **Settings… → Appearance → Sprite Sheet**.
3. Select **Nyx** or **Billy** under **Companion**. The preview updates immediately. Try moving the pointer close, typing a few words, or dragging the character.

**Upgrading** — Quit Nyx from the tray before replacing the executable. Version 1.9.0 reuses your v1.8.0 profile. For portable setups, keep `nyx.portable` and the profile beside the executable. Coming from v1.7.0 or earlier? Keep your old `settings.json` next to the new executable on first launch so Nyx can import it. If you run from source, back up that file before updating the repository.

**Verify the download** — Run `Get-FileHash .\Nyx.exe -Algorithm SHA256` in PowerShell and compare the hash with [Nyx.exe.sha256](https://github.com/MukundhArul/Nyx/releases/download/v1.9.0/Nyx.exe.sha256).

**Profile storage** — Settings now live in `%LOCALAPPDATA%\Nyx` and follow you across executable replacements. Select **Open settings folder** to find them. Nyx keeps a backup and can restore a pinned note or active Pomodoro session after a crash. See the [storage and portable mode guide](POLISH.md#third-pass--storage-upgrades-and-recovery) for migration and recovery details.

## What's new in v1.9.0

- **Smoother animation.** Both cats keep their original 8-bit designs. The [sprite sheets](#sprite-sheets) now contain 1,192 frames, including gradual wake-ups, soft landings and key taps that stay in rhythm with music.
- **Distinct personalities.** Nyx wraps her tail around her paws. Billy nudges his glasses back up. Try a [forehead rub, chin scratch or nose boop](#interactive-petting) while your cat rests.
- **Window perches.** [Drop your cat on a window](#edge-sitting) to ride along as it moves or resizes. Hold **Shift** on release to place freely.

Interactive petting and edge sitting are on by default in Sprite Sheet mode. See the [release notes](https://github.com/MukundhArul/Nyx/releases/tag/v1.9.0) for the full update.

## Settings

The settings window shows your companion beside a moonlit lake. The preview follows the desktop animation and updates as you change size, coat, character or hat. Changes save automatically.

![Nyx beside a moonlit lake with the Appearance tab open](sprites/settings.png)

- **Appearance** lets you switch renderers, choose a companion or coat, and set the desktop size. You can turn typing and scroll reactions on or off independently.
- **Wardrobe** shows the actual pixel art for each hat. Select **None** to remove it.
- **Timers** lets you try a stretch, set water and stretch intervals, configure Pomodoro sessions, and schedule a reminder.

The **Desktop** tab controls edge sitting, always on top, fullscreen hiding, distraction-free mode, returning to the main screen, pinned messages and muting sounds. Start and stop focus sessions under **Timers**. Changes appear immediately in the companion's right-click menu and tray.

Use **Ctrl+1** for Wardrobe, **Ctrl+2** for Appearance, **Ctrl+3** for Timers, **Ctrl+4** for Desktop and **Ctrl+5** for Reminders. Move with **Tab** or **Shift+Tab**, use arrow keys to switch renderers and companions, press **Space** to select and **Esc** to close Settings.

### Reminders

Open **Settings → Reminders** or choose **Manage reminders** from the tray or Timers. Enter a message and a future date and time using your local clock. Select **Add reminder** to save it. Upcoming reminders appear in chronological order.

- Select an entry and choose **Edit** or press **Enter**. The original schedule stays active until you save. **Discard** leaves it unchanged.
- Choose **Cancel reminder** or press **Delete** in the list. **Undo** reverses additions, edits and cancellations in this session. You can also press **Ctrl+Z** while the list has focus.
- Scheduled reminders survive restarts. If Nyx was closed at the scheduled time, the alert appears when you return. Undoing a cancellation after the scheduled time also queues the alert.

## Companions

### Nyx

![Nyx following the pointer, yawning, grooming, waving and listening to music](sprites/preview.gif)

Nyx takes longer pauses between gestures and likes washing a paw. Let the pointer linger near the resting cat for a wave. Move away before approaching again. Both cats take a break between greetings.

### Billy

![Billy the orange tabby waving, typing, sleeping and wearing headphones](sprites/billy-preview.gif)

Billy has a keycap coat, orange stripes and dark sunglasses. Watch the reflections follow your cursor. He puts the shades away when he purrs, grooms, yawns or sleeps. Billy looks around more often and waves sooner than Nyx. His striped tail curls as he settles into a nap. Type while music plays and his paws follow your keystrokes while he keeps bobbing in his violet headphones.

### Personality animations

![Nyx and Billy showing their new gestures side by side](sprites/gestures.gif)

Watch for ear flicks, curious head tilts, slow blinks, occasional sneezes and a tucked-paw loaf pose. Nyx curls her tail around her paws. Billy nudges his sunglasses back up. After four sleeping cycles, Nyx dreams of a crescent moon and Billy dreams of a fish. Move the mouse to wake them.

### How the cats choose what to do

[The sprite behavior engine](behavior.py) varies the pauses and avoids repeating the same gesture. Petting makes grooming more likely, recent typing gives you extra quiet time, and the cats yawn more often late at night or as they get sleepy. These reactions use temporary in-memory state.

Typing, scrolling, dragging, petting, media playback, and stretches take priority. Spontaneous gestures pause during Pomodoro focus periods and resume on a fresh schedule during breaks. Particle Generator keeps its own reactions.

### Interactive petting

![Nyx and Billy reacting to forehead rubs, chin scratches and nose boops](sprites/petting.gif)

With a resting sprite companion, move the pointer back and forth over the forehead or just under the chin. Leave the mouse button up. Keep stroking to sustain the reaction, then pause to let the cat settle. Click the nose for a quick boop. Nyx blinks and flashes a pink nose, while Billy's shades bounce up to reveal his eyes.

Toggle **Interactive petting** under **Settings → Appearance** or **Tray → Reactions**. Ordinary clicks still trigger purring and dragging still moves the cat with this option off.

## Edge sitting

![Side-by-side preview of Nyx and Billy sitting on moving window edges](sprites/perch.gif)

Drag either sprite until its paws are near the top of a window, then release. The cat follows that window as it moves or resizes, keeping its relative position across the top. Leave enough room above the window for the cat. The preview compares both cats on illustrative ledges. Only your selected companion appears on the desktop.

- Drop near the bottom of a display or choose **Sit at bottom of desktop** from the tray to sit above the taskbar.
- Drag away to detach. Hold **Shift** when releasing to skip snapping. Turn snapping off under **Settings → Desktop → Edge sitting**.
- If the window closes, minimizes, maximizes or loses its headroom, the cat settles at the bottom of the desktop. Restarting restores a desktop seat. Window attachments last only for the current session.

## Wardrobe

In the development build, select Nyx or Billy under **Settings → Appearance → Sprite Sheet**. Press **Ctrl+1** to open **Wardrobe**. The preview holds a standing pose so you can see the full outfit even while your desktop cat sleeps. Changes apply immediately. The v1.9.0 download has the original three hats.

![Nyx and Billy in eight combinations of headwear, neckwear and coat palettes](sprites/wardrobe.png)

- **Headwear** includes the crown, wizard hat, party hat, beret, sprout, frog cap and blossom. **Neckwear** adds a bow tie, bell, scarf or bandana. Choose **None** in either row to remove that layer.
- **Coat** changes the fur palette. Nyx has Onyx, Dusk, Mist and Mocha. Billy has Ginger, Cream, Peach and Frost. **Accent** changes accessory colors. The first swatch restores each item's original colors.
- **Saved looks** gives each cat three independent slots. Click an empty slot to save or a filled slot to apply. Use **Save to** to replace or clear a slot. **Original** resets the current outfit and keeps your saved looks.

Right-click the companion or tray icon for quick wardrobe changes. Hats hide during typing, music and stretching. Neckwear tucks away during naps, grooming, yawns, loaf poses and stretches. Particle Generator keeps a separate hat and its own coat presets.

## Controls

| Action | Result |
|---|---|
| Left-click or drag | Pet the companion or move it across the desktop. |
| Right-click the companion or tray icon | Open settings, trigger a stretch, pin a message, or toggle **Always on Top**. |
| Click a track bubble | Dismiss the announcement. |
| **Settings → Appearance** | Preview your companion against a moonlit lake. Choose a renderer, companion and size, then toggle typing and scroll reactions. |
| **Settings → Wardrobe** | Preview clothing and colors, save looks or restore the original design. |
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

Each row holds one animation with transparent **80 × 80** frames. Its JSON entry defines frame durations in milliseconds, head positions, and eye offsets. All characters share the same floor anchor. Nyx uses another available sheet if the selected sheet is unavailable, then falls back to Particle Generator if no valid sheets remain.

Both sheets preserve the original resting poses. Each of the 23 main animations has 24 frames. Three additional rows handle curling up and waking in reverse, landing, and moving the keyboard. Typing can change the paws without restarting the music beat.

| Character | Animations | Frames | Assets | Regenerate |
|---|---:|---:|---|---|
| Nyx | 23 + 3 transitions | 596 | [Sheet](sprites/nyx.png) · [Metadata](sprites/nyx.json) · [Poses](sprites/poses.png) | `node sprites/draw.cjs` |
| Billy | 23 + 3 transitions | 596 | [Sheet](sprites/billy.png) · [Metadata](sprites/billy.json) | `python sprites/billy.py` (requires Pillow) |

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. Run `python sprites/gestures.py` after regenerating both sheets to refresh the side-by-side previews. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` advances animation and drag physics in 20 ms steps. It uses elapsed time to catch up after brief stalls, skips identical sprite frames and slows the animation timer at rest. The Settings preview reuses its last image until the companion changes. Reminders and timers run on a separate one-second clock.

Nyx keeps one decoded sprite sheet and up to 32 composed frames in memory. See the [performance measurements](POLISH.md#sixth-pass--performance-and-animation-timing) for the Windows benchmark and its limitations.

## License and credits

Nyx’s source code is licensed under the MIT License.
