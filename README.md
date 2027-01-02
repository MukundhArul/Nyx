<h1 align="center"><img src="sprites/banner.png" alt="Nyx — Desktop Companion. Nyx wears a frog cap and Billy wears a red beret by a moonlit lake." width="920"></h1>

<p align="center">
  <strong>Two tiny cats. One very important job. Supervise your keyboard.</strong><br>
  A pixel-art desktop companion for Windows that types along, rides on windows and naps on the job.
</p>

<p align="center">
  <a href="https://github.com/MukundhArul/Nyx/releases/download/v1.11.0/Nyx.exe"><strong>🐾 Download Nyx v1.11.0 · Windows x64</strong></a><br>
  <a href="https://github.com/MukundhArul/Nyx/releases/tag/v1.11.0">Release notes</a> ·
  <a href="https://github.com/MukundhArul/Nyx/releases/download/v1.11.0/Nyx.exe.sha256">SHA-256</a> ·
  <a href="#catnaps">Catnaps</a> · <a href="#wardrobe">Wardrobe</a> · <a href="#controls">Controls</a> ·
  <a href="#build-from-source">Build from source</a>
</p>

## Quick start

1. Run [Nyx.exe](https://github.com/MukundhArul/Nyx/releases/download/v1.11.0/Nyx.exe). No installer or Python required.
2. Right-click your cat or its tray icon. In **Settings → Appearance → Sprite Sheet**, pick **Nyx** or **Billy**. One companion lives on your desktop at a time.
3. Try typing a few words, rubbing a forehead or dropping your cat on a window. Lost your little supervisor? Double-click the tray icon to bring them home.

<details>
<summary>📦 Upgrading, portable mode and download verification</summary>

Quit Nyx from the tray before replacing the executable. Your settings, reminders and saved outfits carry over from v1.10.0. Coming from v1.8.0 or v1.9.0? Both cats inherit your previous hat and remember outfit changes separately.

- **Standard setup** stores your profile in `%LOCALAPPDATA%\Nyx`. Choose **Open settings folder** to find it. Nyx keeps a backup and can recover an active Pomodoro deadline and pinned note after a crash.
- **Portable setup** uses an empty `nyx.portable` file beside the executable. Keep that file and your profile with the new copy.
- **Upgrading from v1.7.0 or earlier?** Leave your old `settings.json` beside the new executable for its first launch. If you run from source, back up the old settings file before updating. See the [storage guide](POLISH.md#third-pass--storage-upgrades-and-recovery).
- **Verify your copy** by running `Get-FileHash .\Nyx.exe -Algorithm SHA256` in PowerShell. Compare the result with [Nyx.exe.sha256](https://github.com/MukundhArul/Nyx/releases/download/v1.11.0/Nyx.exe.sha256).

</details>

<a id="catnaps"></a>
## 🌙 New in v1.11.0 · The Catnap Update

Keyboard supervision is exhausting. Leave the desktop quiet for about 30 seconds, then watch your cat settle in. Music or video playback can keep them awake.

### Sprite Sheet · Two cats, two dreams

<p align="center"><img src="sprites/sprite-naps.gif" width="336" alt="Nyx curls up and dreams of a crescent moon while Billy tucks his paws under his chin and dreams of a fish."></p>

Nyx curls her tail beside her paws, breathes slowly and flicks an ear. Billy’s shades slip down as he nods off, then his striped tail wraps around his side. After a few breaths, look for a moon or a fish. The preview skips ahead to the dreams.

### Particle Generator · Seven sleepy coats

<p align="center"><img src="sprites/particle-sleep.gif" width="528" alt="Black, Ginger and Calico particle cats settle into a rounded curl, breathe under floating pixel Zs and wake up."></p>

The springy cat rests its chin on tucked paws. Its back rises with each breath, one ear twitches and a tiny pixel Z floats away. All seven coats share the new pose.

**Try it** in **Settings → Appearance**. Choose either mode, then move the mouse halfway through a nap to see your cat uncurl from that exact pose. Start typing for a quicker wake-up.

## Wardrobe

### 🧵 The tiny tailor is open

Press **Ctrl+1** in Settings. The moonlit preview holds a standing pose, even if your desktop cat is asleep. Changes appear immediately.

<p align="center"><img src="sprites/wardrobe.png" width="704" alt="Nyx and Billy model eight outfits, including frog caps, scarves, a crown and a beret."></p>

**Dress like the cover stars**

| 🐈‍⬛ Nyx · Pond patrol | 🐈 Billy · Café regular |
|---|---|
| Onyx coat · Frog cap · Bell · Mint | Ginger coat · Beret · Bow tie · Classic |

Mix **seven hats** with **four neckpieces**. The beret, sprout, frog cap and blossom join the crown, wizard hat and party hat. Add a bow tie, bell, scarf or bandana. Choose **None** to remove just that layer.

- **Coats** · Nyx wears Onyx, Dusk, Mist or Mocha. Billy wears Ginger, Cream, Peach or Frost.
- **Accents** · Pick Mint, Sky, Lilac, Honey or Rose. The first swatch, Classic, restores each accessory’s original colors.
- **Saved looks** · Each cat gets three slots. Click an empty slot to save or a filled slot to wear it. **Save to** lets you replace or clear a slot. **Original** restores the default look and keeps your favorites.

<details>
<summary>🪞 Peek inside the dressing room</summary>

![Nyx trying on a mint frog cap and bell in the Wardrobe tab](sprites/wardrobe-settings.png)

Right-click the cat or tray icon for quick outfit changes. Hats come off for typing, music and stretches. Neckwear tucks away during naps, grooming, yawning, loaf poses and stretches. Particle Generator keeps its own hat and coat presets.

</details>

## Companions

| 🐈‍⬛ Nyx | 🐈 Billy |
|---|---|
| Quiet company. Washes a paw between tasks, curls her tail around her feet and dreams of the moon. | A tabby made of tiny keycaps. Waves sooner, nudges his shades up and dreams of fish. |
| [Watch Nyx’s animations](sprites/preview.gif) | [Watch Billy’s animations](sprites/billy-preview.gif) |

<p align="center"><img src="sprites/gestures.gif" width="576" alt="Nyx and Billy flick their ears, tilt their heads and settle into naps."></p>

Give the pointer a moment near a resting cat for a wave. Move away before approaching again. Watch for slow blinks, little sneezes and the occasional loaf. After about 30 seconds of inactivity, the cats usually fall asleep. Music and video can keep them awake.

[Their behavior](behavior.py) varies with the time of day, recent typing and petting. Spontaneous gestures pause during Pomodoro focus periods. Typing while music plays moves the paws without interrupting the beat.

### Interactive petting

<p align="center"><img src="sprites/petting.gif" width="576" alt="Both cats reacting to forehead rubs, chin scratches and nose boops."></p>

Move the pointer back and forth over the forehead or under the chin without clicking. Keep stroking to sustain the reaction. **Click the nose** for a tiny pink blink from Nyx or a glimpse behind Billy’s sunglasses.

Turn this off under **Settings → Appearance → Interactive petting** or **Tray → Reactions**. Ordinary clicks still trigger purring and dragging still moves the cat.

## Edge sitting

<p align="center"><img src="sprites/perch.gif" width="480" alt="The two cats balancing on moving window edges in a side-by-side preview."></p>

Drop your cat with its paws near the top of a window. Leave a little room above it. Your cat will ride along when the window moves or resizes.

- Drop near the bottom of a display or choose **Sit at bottom of desktop** from the tray to sit above the taskbar.
- Drag away to detach. Hold **Shift** on release to skip snapping, or turn it off under **Settings → Desktop → Edge sitting**.
- If the window closes, minimizes, maximizes or runs out of room, your cat settles at the desktop edge. Window attachments last for one session.

## Controls

| Your move | Your cat’s response |
|---|---|
| Click or drag | Purr or move to a new spot. |
| Right-click the cat or tray icon | Open Settings, change outfits, stretch, pin a message or toggle **Always on Top**. |
| Click a track bubble | Dismiss the song announcement. |
| Double-click the tray icon | Return to the middle of the main display. |
| Choose **Exit Nyx** | Clock out and stop input listeners. |

### Scroll reactions

<p align="center"><img src="sprites/scroll.gif" width="576" alt="Nyx and Billy paw at a scrolling strip of paper."></p>

Scroll vertically to unroll a paper strip. Reverse the wheel to wind it back. Typing, dragging, petting and stretching interrupt the game. Toggle **Paper roll on scroll** in Appearance.

## Settings

| Shortcut | Tab | What you can change |
|---|---|---|
| **Ctrl+1** | Wardrobe | Headwear, neckwear, colors and saved looks |
| **Ctrl+2** | Appearance | Companion, renderer, size, typing, petting and scrolling |
| **Ctrl+3** | Timers | Water breaks, stretches, Pomodoro sessions and reminders |
| **Ctrl+4** | Desktop | Visibility, edge sitting, fullscreen hiding, distraction-free mode, messages and sound |
| **Ctrl+5** | Reminders | Upcoming reminders, edits, cancellations and undo |

Use **Tab** and **Shift+Tab** to move focus, arrow keys to change companions or renderers, **Space** to select and **Esc** to close. Changes save automatically.

<details>
<summary>⏰ Breaks, focus sessions and reminders</summary>

Stretch reminders default to 30 minutes and water reminders to 60. Pomodoro starts disabled, with 25-minute focus sessions and five-minute breaks. Timers keep running silently while fullscreen or distraction-free mode hides your cat.

Open **Settings → Reminders** or **Manage reminders** from Timers or the tray. Enter a message and future local time, then choose **Add reminder**.

- Select a reminder and press **Enter** to edit. The original schedule stays active until you save. **Discard** leaves it unchanged.
- **Delete** cancels a reminder. **Undo** or **Ctrl+Z** reverses additions, edits and cancellations until you quit.
- Reminders survive restarts. If Nyx was closed at the scheduled time, the alert appears when you return.

</details>

<details>
<summary>🎨 Sprite Sheet or Particle Generator?</summary>

**Sprite Sheet** gives Nyx and Billy 1,192 frames between them, nine gaze directions and separate wardrobes. Closed eyes and foreground effects take priority over gaze.

**Particle Generator** gives Nyx round cheeks and a soft, springy body. Choose Black, Slate, Navy, Espresso, Tuxedo, Ginger or Calico. Enable **Particle play** under Appearance or **Tray → Reactions** for forehead rubs and paper scrolling. Switching back restores your sprite companion.

The particle gestures draw inspiration from [Comnyang](https://comnyang.com/en). See [particle_cat.py](particle_cat.py) and [particle_play.py](particle_play.py).

</details>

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

Run the commands from the project root. [draw.cjs](sprites/draw.cjs) draws Nyx and exports the sheets, metadata, poses, and previews. Run `python sprites/gestures.py` after regenerating both sheets to refresh the side-by-side previews. Run `python sprites/outfits.py` to redraw the banner and wardrobe gallery using the app renderer. Rebuild the executable after changing bundled sprites.

## How it works

[app.py](app.py) runs a transparent PyQt6 window. `MonitorThread` listens for mouse and keyboard activity through `pynput` and checks window titles for media activity. Typing reactions use keypress timing. Media detection depends on the titles exposed by each app.

`PetWidget` advances animation and drag physics in 20 ms steps. It uses elapsed time to catch up after brief stalls, skips identical sprite frames and slows the animation timer at rest. The Settings preview reuses its last image until the companion changes. Reminders and timers run on a separate one-second clock.

Nyx keeps one decoded sprite sheet and up to 32 composed frames in memory. See the [performance measurements](POLISH.md#sixth-pass--performance-and-animation-timing) for the Windows benchmark and its limitations.

## License and credits

Nyx’s source code is licensed under the MIT License.
