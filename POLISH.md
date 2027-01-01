# Nyx quality roadmap

Work through one row at a time. Each change should be small enough to try on a working desktop before starting the next.

## First pass · Placement and recovery

Nyx v1.8.0 starts near the lower-right corner of the main display. Drag a companion to put it somewhere else. Nyx saves the position on release, relative to the usable area of that display. It preserves the saved display when temporarily falling back to another one.

Double-click the tray icon or choose **Bring to main screen** to center the companion and save that location. The margin follows the companion size, so the invisible part of its window can extend past the edge.

Automated checks cover relaunch, invalid coordinates, negative desktop coordinates, changed display sizes, display fallback and tray recovery. Before release, try a physical docking cycle with different scale factors on the two monitors. Check that an intentional move while undocked takes precedence when reconnecting.

## Second pass · Fullscreen and distraction-free mode

In v1.8.0, open **Settings → Desktop**.

- **Hide in fullscreen** is enabled by default and saved across launches. Nyx checks whether the foreground app's content covers the companion's display. Moving focus to another monitor keeps a previously detected fullscreen window under observation. Two clear polls prevent brief focus changes from immediately showing the companion.
- **Distraction-free mode** hides Nyx until you disable it or quit. Toggle it from Settings or the tray. Turning it off leaves automatic fullscreen hiding active. Double-clicking the tray icon ends manual mode and moves Nyx to the main screen.
- While hidden, the animation timer pauses. Timers continue silently. Click each queued alert after returning to see the next one. Repeated water and stretch prompts are combined. Scheduled messages remain separate and are saved until dismissed. Music track announcements are skipped.

Run `python tests/test_fullscreen.py` on Windows. The test uses a transparent native window and simulated focus changes. Before release, try a browser video, an exclusive fullscreen game, a presentation on a second monitor and a task switch while a reminder is due. Borderless windows that fill the entire display can count as fullscreen even when they are regular applications.

## Third pass · Storage, upgrades and recovery

Nyx v1.8.0 uses `%LOCALAPPDATA%\Nyx\settings.json`. Use **Open settings folder** in Settings to find the active profile. Preferences, reminders, position and queued alerts live there. These files are local JSON and may contain personal text.

- **Upgrading from v1.7 or earlier** — Quit the old copy and run the new executable beside the old `settings.json` once. On first launch Nyx imports that file if there is no existing local profile or backup. It leaves the original alone. If moving to a different folder, copy the old file beside the new executable before first launch.
- **Later updates** — Quit the old copy and run the new executable from any folder. One writer can use the profile at a time. A newer schema opens read-only to prevent accidental downgrades.
- **Portable mode** — Before launching, create an empty `nyx.portable` file beside the executable in a writable folder. This selects a separate profile in that folder. To bring your normal preferences along, copy the current settings file there after quitting. Remove the marker to return to the local profile.
- **Interrupted saves** — A temporary file is flushed before replacing the live file. Nyx keeps the previous preferences in `settings.json.bak`. If the current file is unreadable JSON, its bytes are kept in `settings.json.corrupt` and the backup is restored. If both fail to parse, Nyx uses defaults. A failed save leaves changes in memory. Correct the permissions or free disk space, then click **Not saved · Retry**.
- **Unexpected exit** — On the next launch, Nyx restores the last pinned note and any active focus or break timer using its deadline. A timer that expired during downtime generates a queued alert. Normal exit clears the session. Quiet mode, live media and input activity are not restored.

Run `python tests/test_settings_store.py` with the project virtual environment. These tests use temporary profiles. Source users updating via Git should back up their old tracked settings file before pulling the change that removes it from version control.

## Fourth pass · Settings, tray and keyboard controls

The tray and the companion's right-click menu use the same controls as Settings. Try switching renderers from the tray with **Appearance** open. The character and coat choices follow the active renderer. Turn off **Particle play** to disable paper rolling in particle mode. Your scroll preference stays saved for sprite mode and for when you turn Particle play back on.

**Desktop** groups window visibility, position recovery, pinned messages and alert sounds. Muting sounds leaves visible alerts enabled. **Timers** includes Pomodoro start and stop controls. Enable focus sessions to start a timer or enter a task.

Open Settings from the tray and press **Ctrl+1** through **Ctrl+5** to jump to a tab. Use **Tab** and **Shift+Tab** between controls, arrow keys within the renderer and companion groups, **Space** to select, and **Esc** to close Settings. The focus outline follows the keyboard.

Run `python tests/test_controls.py` on Windows. The tests exercise both directions of control changes, dependency rules, audio muting and keyboard navigation with a temporary profile. Before release, check the tray with Windows Narrator and try the controls at increased display scaling.

## Fifth pass · Reminder manager

Use **Ctrl+5** in Settings or **Manage reminders** from the tray or Timers. The list is ordered by local time. Each change saves immediately. The manager keeps undo history in memory until exit, removes fired entries from that history and keeps unsaved text as a new draft if a reminder fires during an edit.

Run python tests/test_controls.py to check validation, keyboard actions, duplicate reminders, undo, restart, editing and delivery. The fullscreen tests cover queued alerts while hidden.

## Sixth pass · Performance and animation timing

Animation uses elapsed time and fixed 20 ms simulation steps. It catches up by at most five steps after a delay, then drops excess time so waking a computer cannot trigger a long burst of work. Idle sprites redraw when the pose, gaze or alert changes. Sleeping sprites check every 80 ms. Input wakes the companion immediately. Particle animation can present every 40 ms at rest and returns to a 20 ms interval during interaction.

Only one sheet stays decoded. The composed frame cache holds 32 entries, down from 128. A single timer handles successive music bubbles. The preview skips unchanged captures and releases its displayed image when closed.

### Windows measurements

One paired run on the same Windows PC with Python 3.11.9 and PyQt6. Each pair shows Phase 5 → Phase 6. CPU is process time as a percentage of one logical core. Memory is the working set at the end of each sample. Paint counts include preview captures. The last column measures the 95th percentile of time between paints, including intentional holds.

| Scenario | CPU % | Memory (MiB) | Paints/s | Simulation steps/s | Paint gap (ms) |
|---|---:|---:|---:|---:|---:|
| Idle sprite | 2.81 → 1.25 | 82.5 → 79.3 | 50.0 → 4.4 | 50.0 → 50.0 | 21 → 400 |
| Sleeping sprite | 3.13 → 0.63 | 82.9 → 79.6 | 50.0 → 2.6 | 50.0 → 49.6 | 21 → 401 |
| Typing with stalls | 3.76 → 5.00 | 83.0 → 79.8 | 52.7 → 46.4 | 46.7 → 50.0 | 56 → 53 |
| Settings preview | 5.63 → 0.94 | 145.7 → 142.7 | 62.9 → 8.8 | 50.0 → 50.0 | 21 → 360 |
| Particle idle | 7.18 → 3.12 | 145.0 → 142.0 | 50.0 → 26.3 | 50.0 → 49.9 | 21 → 41 |

Typing used more CPU in this run while maintaining the target simulation speed. The 95th percentile from simulated key handler entry to the next completed paint was 0.7 → 1.2 ms. This excludes OS input delivery and display latency. The preview still increases the working set substantially. Particle idle was measured after closing Settings.

To repeat from source, install `psutil` in the development environment and run `python tests/benchmark.py` on each revision. The comparison above used the app modules from the two local PyInstaller builds in separate Python processes with the same test harness. It measures rendering with a temporary profile, fixed cursor, input hooks and fullscreen polling disabled. Each scenario warms up for 800 ms and samples for about five seconds. The typing test simulates a key every 130 ms and blocks the event loop for 45 ms every 300 ms. Short samples vary with system load and Windows CPU accounting.

## Seventh pass · Windows CI and release validation

Run `python tools/verify.py --build` using the [build environment](README.md#test-and-package-a-windows-executable). Each test script runs in a separate process so the native Windows fullscreen test and offscreen keyboard tests can use different Qt backends. The renderer checks cover 1,192 frames, nine gaze directions, closed eyes, transitions, both renderers and all three sizes.

The build checks the Windows x64 GUI header and compares embedded assets byte for byte with the source. It launches the packaged executable with a restricted PATH, no adjacent source or sprites and a 45-second timeout. The `--smoke-test` mode skips global input hooks, uses temporary settings, opens Settings, exercises both cats and Particle Generator and exits. Normal startup still uses the user's profile and input hooks.

### Release checklist

1. Review the commit and its Windows CI results. Check the downloaded build on a Windows desktop, including tray actions, input reactions, audio and an upgrade using a disposable copy of an older profile.
2. Push a new version tag in the form `vMAJOR.MINOR.PATCH` on that commit. The tag run builds from a clean checkout. Only the draft job has release write permission. It checks the tag target, downloaded executable and checksum against the validated build, then creates a draft with generated notes. Existing releases and drafts block duplicate creation.
3. Review the draft's notes, migration instructions and both assets. Compare `(Get-FileHash .\Nyx.exe -Algorithm SHA256).Hash` with the first field of `Nyx.exe.sha256`. Publish manually when ready. The checksum checks file integrity and does not provide publisher identity.
4. If validation fails, inspect the failing step. Rerun the same revision for infrastructure errors. For code fixes, use a new tag. If an upload was interrupted, inspect the existing draft before retrying. Keep the previous public release available until the replacement is verified.

## Phase 9A · Sprite behavior

The scheduler uses the existing simulation clock and cursor sample. Nyx pauses 8–13 seconds between idle gestures and Billy pauses 5–9 seconds. A greeting requires a short hover, then a departure and a cooldown. User input cancels pending gestures. No behavior history is saved.

Run `python tests/test_behavior.py` to simulate an hour of browsing for each cat and check gesture selection, interruptions, and greeting timing. The renderer tests exercise both profiles against the actual sprite sheets.

## Phase 9B · Personality animations

Each cat has seven new 24-frame rows. Idle gestures start and end in the original resting pose. Dream sequences join the sleeping loop at its first frame, leaving the wake-up logic and low-frequency sleep timer intact. The renderer tests compare the endpoints of every new row against the corresponding base pose. Sneezes have a separate 90–180 second cooldown.

## Phase 9C · Interactive petting

The sprite renderer maps the pointer to the current frame’s head coordinates at all three desktop sizes. Side-to-side travel must reverse within the forehead or chin region. Only pointer motion counts. A nose click is confirmed on release after drag detection. Continued strokes sustain frames 8–15, with separate entrance and recovery frames. The gesture detector keeps no cursor trail.

## Phase 10 · Desktop and window edges

Sprite drops use Qt logical coordinates. The Windows adapter queries visible frame bounds only on a potential window drop and follows the chosen handle and process while attached. It converts physical offsets relative to each monitor origin. The saved position contains the display, normalized coordinates and a bottom-edge flag. Closing a window or losing usable space triggers a desktop landing.

Run `python tests/test_placement.py` to check mixed-scale geometry, a native test window, desktop recovery, and tray controls.

## Reference points

These are observations from public product pages and documentation. The priorities above come from reviewing Nyx's code.

- [Roly-Poly Panda](https://store.steampowered.com/app/5369580) documents tray double-click recovery and a way to return a lost pet to the main screen. That recovery path informed the first pass.
- [Comnyang](https://www.comnyang.com/en) describes an edge peek during video playback, with reminders still available. Nyx should preserve that distinction between distraction and useful alerts.
- [Microsoft's settings guidelines](https://learn.microsoft.com/en-us/windows/apps/design/app-settings/guidelines-for-app-settings) recommend immediate feedback and a central place for preferences. Nyx already applies changes immediately.
- [DesktopPet](https://github.com/noahpangilinan/desktopPet) describes automated builds on pushes and release packaging on tags. This is a useful model for making releases reproducible.
