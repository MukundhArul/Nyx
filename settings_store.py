"""Versioned local preferences, with same-directory atomic replacement."""
from copy import deepcopy
from datetime import datetime
import json
import math
import os
from pathlib import Path
import tempfile


VERSION = 1


class NewerProfile(OSError):
    """A downgrade must never replace a profile it cannot interpret."""


def settings_path(app_dir, local_dir):
    root = Path(app_dir)
    if not (root / "nyx.portable").is_file():
        root = Path(local_dir) / "Nyx"
    return root / "settings.json"


def atomic_write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".nyx-", suffix=".tmp", delete=False)
    try:
        with temp:
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def valid_reminder(item):
    if not isinstance(item, dict) or not isinstance(item.get("message"), str):
        return False
    try:
        return bool(item["message"].strip()) and datetime.fromisoformat(item.get("time")).tzinfo is None
    except (TypeError, ValueError):
        return False


def decode(raw):
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data, dict) or not data:
        raise ValueError("Empty or invalid profile")
    version = data.get("schema_version", 0)
    if type(version) is not int or version < 0:
        raise ValueError("Invalid profile version")
    if version > VERSION:
        raise NewerProfile("Open this profile with a newer version of Nyx.")
    # Reject invalid floating-point values before copying any unknown keys.
    json.dumps(data, allow_nan=False)
    return data


class SettingsStore:
    def __init__(self, path, defaults, choices, legacy=None):
        self.path = Path(path)
        self.backup = self.path.with_suffix(".json.bak")
        self.legacy = Path(legacy) if legacy else None
        self.defaults = defaults
        self.choices = choices
        self.notice = ""
        self.error = ""
        self.read_only = False

    def normalize(self, data):
        # Old profiles have no version tag. Keep unknown fields for compatibility.
        clean = deepcopy(self.defaults)
        clean.update(data)
        clean["schema_version"] = VERSION
        if clean.get("coat_preset") == "charcoal":
            clean["coat_preset"] = "slate"
        for key, default in self.defaults.items():
            if isinstance(default, bool) and type(clean[key]) is not bool:
                clean[key] = default
        for key, allowed in self.choices.items():
            if not isinstance(clean[key], str) or clean[key] not in allowed:
                clean[key] = self.defaults[key]
        if clean["scale_factor"] not in (2, 3, 4):
            clean["scale_factor"] = self.defaults["scale_factor"]
        for key in ("stretch_interval_min", "water_interval_min", "pomo_focus_min", "pomo_break_min"):
            minimum = 1 if key == "pomo_focus_min" else 0
            if type(clean[key]) is not int or not minimum <= clean[key] <= 999:
                clean[key] = self.defaults[key]
        for prefix in ("matrix_", "matrix_nose_"):
            for channel in "rgb":
                key = prefix + channel
                if key in clean and (type(clean[key]) is not int or not 0 <= clean[key] <= 255):
                    if key in self.defaults:
                        clean[key] = self.defaults[key]
                    else:
                        del clean[key]
        for key, valid in (("reminders", valid_reminder),
                           ("pending_alerts", lambda s: isinstance(s, str) and s.strip())):
            items = clean.get(key, [])
            clean[key] = [item for item in items if valid(item)] if isinstance(items, list) else []
        return clean

    def load(self):
        # A known profile takes precedence over a stale copy beside a new executable.
        candidates = [self.path, self.backup]
        if self.legacy and self.legacy != self.path:
            candidates.append(self.legacy)
        damaged = False
        for source in candidates:
            if source == self.legacy and source != self.path and damaged:
                break
            try:
                raw = source.read_bytes()
                data = decode(raw)
            except FileNotFoundError:
                continue
            except (ValueError, RecursionError):
                damaged = True
                continue
            except OSError as exc:
                self.read_only = True
                self.error = str(exc)
                return self.normalize({})
            clean = self.normalize(data)
            if source == self.backup:
                self.notice = "Restored settings from backup"
            elif source != self.path:
                self.notice = "Imported your previous settings"
            elif data.get("schema_version") == VERSION and clean == data and self.backup.is_file():
                return clean
            if source == self.path and any(data[k] != clean.get(k) for k in data if k != "schema_version"):
                self.notice = "Repaired invalid preferences"
            self.save(clean)
            return clean
        clean = self.normalize({})
        if damaged:
            self.notice = "Settings damaged. Using defaults"
        self.save(clean)
        return clean

    def save(self, data):
        if self.read_only:
            return False
        try:
            payload = json.dumps(self.normalize(data), indent=2, allow_nan=False).encode()
            prior = None
            try:
                raw = self.path.read_bytes()
                prior = decode(raw)
            except FileNotFoundError:
                pass
            except (ValueError, RecursionError):
                # Keep the broken bytes for manual recovery before making repairs.
                atomic_write(self.path.with_suffix(".json.corrupt"), raw)
            changed = prior is None or raw != payload
            if changed or not self.backup.is_file():
                # Never resurrect a completed timer from the previous generation.
                previous = self.normalize(prior if prior is not None else data)
                previous.pop("_session", None)
                atomic_write(self.backup, json.dumps(previous, indent=2).encode())
            if changed:
                atomic_write(self.path, payload)
            self.error = ""
            return True
        except (OSError, ValueError, TypeError, RecursionError) as exc:
            self.error = str(exc)
            return False


def recover_session(settings, now):
    """An active session is cleared on normal exit. Only resume after interruption."""
    session = settings.pop("_session", {})
    if not isinstance(session, dict):
        return "", "", "focus", 0
    note = session.get("note", "")
    task = session.get("task", "")
    mode = session.get("mode")
    end = session.get("end")
    remaining = 0
    if (settings["pomodoro_enabled"] and mode in ("focus", "break")
            and type(end) in (int, float) and 0 < end <= now + 999*60 + 1):
        remaining = max(0, math.ceil(end - now))
        if not remaining:
            settings["pending_alerts"].append(
                "Focus finished while Nyx was closed." if mode == "focus"
                else "Break finished while Nyx was closed.")
    return (note if isinstance(note, str) else "",
            task if remaining and isinstance(task, str) else "",
            mode if remaining else "focus", remaining)
