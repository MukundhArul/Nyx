import sys
import base64
import time
import os
import json
import math
import random
from pathlib import Path
from functools import lru_cache
from settings_store import SettingsStore, settings_path, recover_session
from PyQt6.QtCore import QLockFile, QSignalBlocker
from PyQt6.QtGui import QShortcut
from PyQt6.QtWidgets import QMessageBox
from datetime import datetime
import ctypes
from ctypes import wintypes
# pyrefly: ignore [missing-import]
from PyQt6.QtWidgets import (QApplication, QWidget, QMenu, QInputDialog, QSystemTrayIcon,
                             QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QCheckBox, 
                             QPushButton, QSpinBox, QGroupBox,
                             QTabWidget, QSizePolicy)
# pyrefly: ignore [missing-import]
from PyQt6.QtGui import (QPainter, QCursor, QColor, QFont, QPixmap,
                         QIcon, QPolygonF, QRadialGradient)
# pyrefly: ignore [missing-import]
from PyQt6.QtCore import Qt, QPoint, QPointF, QRect, QTimer, pyqtSignal, QThread
from pynput import mouse, keyboard
# pyrefly: ignore [missing-import]
import pygetwindow as gw
from behavior import Behavior, gestures
from petting import FaceTouch
from particle_play import ParticlePlay
from particle_cat import ParticleCat
from settings_scene import preview_scene
from reminders import ReminderManager
import placement
from window_edges import WindowEdges

APP_DIR = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = getattr(sys, '_MEIPASS', APP_DIR)
PROFILE = settings_path(APP_DIR, os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
SETTINGS_FILE = str(PROFILE)
SPRITE_CHARACTERS = {"nyx": "Nyx", "billy": "Billy"}
DEFAULT_SETTINGS = {
    "render_mode": "sheet",
    "particle_play": True,
    "sprite_petting": True,
    "edge_sitting": True,
    "mute_alerts": False,
    "sprite_character": "nyx",
    "scale_factor": 3.0,
    "react_to_typing": True,
    "react_to_scroll": True,
    "stretch_interval_min": 30,
    "water_interval_min": 60,
    "pomodoro_enabled": False,
    "pomo_focus_min": 25,
    "pomo_break_min": 5,
    "reminders": [],
    "always_on_top": True,
    "hide_fullscreen": True,
    "matrix_r": 24,
    "matrix_g": 24,
    "matrix_b": 27,
    "coat_preset": "black",
    "accessory": "none"
}

ACCESSORIES = {
    "none": {
        "name": "None",
        "icon": "❌",
        "desc": "Natural Nyx without accessories",
        "sprite": [],
        "colors": {},
    },
    "crown": {
        "name": "Golden Crown",
        "icon": "👑",
        "desc": "Honey gold with a turquoise gem",
        "sprite": [
            ".....##.....",
            "##..#LL#..##",
            "#L##LGGL##L#",
            "#GLGGSSGGLG#",
            ".#GGSTTSGG#.",
            ".#LSSTTSSL#.",
            ".#GGGLLGGG#.",
            "..########..",
        ],
        "colors": {
            "#": QColor("#4b2934"), "L": QColor("#fff4aa"),
            "G": QColor("#ffc64d"), "S": QColor("#c67827"),
            "T": QColor("#4bf4d6"),
        },
    },
    "wizard": {
        "name": "Wizard Hat",
        "icon": "🧙",
        "desc": "Midnight violet with a gold star",
        "sprite": [
            ".........####...",
            ".......##LLPP#..",
            "......#LLPP###..",
            "......#LPPS#....",
            ".....#LPPPS#....",
            ".....#LPGPPS#...",
            "....#LPGGGPS#...",
            "....#LPPGPPS#...",
            "...#LPPPPPSSS#..",
            "...#BBBBGGBBB#..",
            "..##BBBGLLGBB##.",
            ".#LLPPPPGGPPPS#.",
            "#PPPPPPPPPPSSSS#",
            ".##############.",
        ],
        "colors": {
            "#": QColor("#241936"), "L": QColor("#c7adff"),
            "P": QColor("#8863d5"), "S": QColor("#533891"),
            "B": QColor("#452455"), "G": QColor("#ffce59"),
        },
    },
    "party": {
        "name": "Party Hat",
        "icon": "🎉",
        "desc": "Candy stripes and a sunny pom-pom",
        "sprite": [
            "....##....",
            "...#LY#...",
            "...#YY#...",
            "....##....",
            "....PP....",
            "...#PP#...",
            "...#LW#...",
            "..#LWWP#..",
            "..#WPPD#..",
            ".#PPPDWW#.",
            ".#PDWWWG#.",
            "#WWWWGGGG#",
            "#GGGGGGGG#",
            ".########.",
        ],
        "colors": {
            "#": QColor("#46233c"), "L": QColor("#fff5bd"),
            "Y": QColor("#ffcb55"), "P": QColor("#ff7994"),
            "D": QColor("#df447b"), "W": QColor("#fff4e4"),
            "G": QColor("#5fe1cd"),
        },
    },
}

COAT_PRESETS = {
    "black": {
        "name": "Black",
        "icon": "🌑",
        "r": 24, "g": 24, "b": 27,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#18181B",
        "desc": "Classic sleek obsidian midnight shade"
    },
    "slate": {
        "name": "Slate",
        "icon": "🌪️",
        "r": 72, "g": 78, "b": 92,
        "nose_r": 255, "nose_g": 150, "nose_b": 170,
        "hex": "#484E5C",
        "desc": "Cool smoky graphite slate shade"
    },
    "navy": {
        "name": "Navy",
        "icon": "🌊",
        "r": 34, "g": 56, "b": 96,
        "nose_r": 255, "nose_g": 145, "nose_b": 175,
        "hex": "#223860",
        "desc": "Deep oceanic midnight starlight blue"
    },
    "espresso": {
        "name": "Espresso",
        "icon": "☕",
        "r": 84, "g": 52, "b": 38,
        "nose_r": 255, "nose_g": 155, "nose_b": 160,
        "hex": "#543426",
        "desc": "Rich roasted coffee mocha brown"
    },
    "tuxedo": {
        "name": "Tuxedo",
        "icon": "🎩",
        "r": 24, "g": 24, "b": 27,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#24242A",
        "desc": "Dapper black cat with crisp white chest ascot"
    },
    "ginger": {
        "name": "Ginger",
        "icon": "🧡",
        "r": 230, "g": 120, "b": 38,
        "nose_r": 255, "nose_g": 145, "nose_b": 160,
        "hex": "#E67826",
        "desc": "Warm marmalade tabby with sweet cinnamon stripes"
    },
    "calico": {
        "name": "Calico",
        "icon": "🎨",
        "r": 218, "g": 222, "b": 228,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#DADEE4",
        "desc": "Soft light grey with abstract ginger and obsidian blotches"
    }
}

# Original grid sizes keep the sprite renderer's shadows and drag pivot stable.
SHEET_GRIDS = {
    "IDLE": (32, 33), "PURRING": (32, 33), "WATCHING": (32, 33),
    "VIBING": (32, 33), "TYPING": (46, 41), "TYPING_MUSIC": (46, 41),
    "DRAGGED": (32, 39), "STRETCHING": (55, 37), "SLEEPING": (32, 33),
}


def profile_store():
    legacy = Path(APP_DIR) / "settings.json" if Path(SETTINGS_FILE) == PROFILE else None
    return SettingsStore(SETTINGS_FILE, DEFAULT_SETTINGS, {
        "sprite_character": SPRITE_CHARACTERS,
        "render_mode": ("sheet", "particles"),
        "accessory": ACCESSORIES,
        "coat_preset": COAT_PRESETS,
    }, legacy)


def load_settings():
    return profile_store().load()

def save_settings(settings):
    return profile_store().save(settings)

@lru_cache(maxsize=1)
def decode_sheet(encoded):
    # Keep only the active sheet expanded. Loading from bytes also avoids Qt's
    # implicit file pixmap cache retaining a second copy after a character swap.
    image = QPixmap()
    image.loadFromData(encoded, "PNG")
    return image


class SettingsWindow(QWidget):
    def __init__(self, pet_widget):
        super().__init__()
        self.pet = pet_widget
        self.setWindowTitle("Nyx Settings")
        self.setObjectName("settings")
        self.setWindowIcon(QIcon(os.path.join(RESOURCE_DIR, "cat.ico")))
        self.resize(790, 620)
        self.setStyleSheet("""
            QWidget { color:#ebeaf8; font: 13px 'Segoe UI'; background:transparent; }
            QWidget#settings { background:#14141f; }
            QLabel#title { font-size:24px; font-weight:700; }
            QLabel#hint { color:#acaec6; }
            QTabWidget::pane { border:0; }
            QTabBar::tab { padding:10px 10px; color:#acaec6; border-bottom:2px solid #303045; font-weight:600; }
            QTabBar::tab:selected { color:#c5b3ff; border-color:#b29aff; }
            QTabBar::tab:selected:focus { background:#44405a; border-color:#9fffea; }
            QTabBar::tab:hover { color:white; }
            QGroupBox { border:1px solid #343449; border-radius:13px; background:#202031;
                        padding:27px 6px 4px; font-weight:600; }
            QGroupBox::title { subcontrol-origin:margin; left:16px; top:10px; color:#d5d4eb; }
            QPushButton, QLineEdit, QSpinBox, QDateTimeEdit {
                border:1px solid #414158; border-radius:8px; background:#2d2d43;
                padding:7px 10px; min-height:18px; }
            QPushButton { font-weight:600; }
            QPushButton:hover { background:#3a3855; border-color:#9381d0; }
            QPushButton:checked { background:#453866; border-color:#ba9aff; color:#f7efff; }
            QPushButton:focus, QLineEdit:focus, QDateTimeEdit:focus, QSpinBox:focus { border:2px solid #9fffea; padding:6px 9px; }
            QPushButton#primary {background:#b9a1ff; color:#211c3b;}
            QPushButton#primary:focus {border:2px solid white; background:#544480; color:white;}
            QCheckBox {spacing:8px; padding:3px; border:2px solid transparent; border-radius:5px;}
            QCheckBox::indicator {width:14px; height:14px; border:2px solid #676780; border-radius:4px; }
            QCheckBox::indicator:checked {background:#92e7cb; border:3px solid #386459; width:12px; height:12px;}
            QCheckBox:focus { border-color:#9fffea; }
            QCheckBox::indicator:disabled {border-color:#56566d;}
            QCheckBox::indicator:checked:disabled {background:#9898aa;}
            QWidget:disabled {color:#8888a2;}
        """)
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(22)
        self.scene = QLabel()
        self.scene.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Ignored)
        self.scene.setFixedWidth(258)
        self.scene.setMinimumHeight(482)
        root.addWidget(self.scene)
        right = QVBoxLayout()
        root.addLayout(right, 1)
        heading = QHBoxLayout()
        title = QLabel("Settings")
        title.setObjectName("title")
        heading.addWidget(title)
        heading.addStretch()
        self.storage = QPushButton()
        self.storage.clicked.connect(self.storage_action)
        self.update_storage_status()
        heading.addWidget(self.storage)
        right.addLayout(heading)
        self.tabs = QTabWidget()
        right.addWidget(self.tabs)

        def page(name):
            panel = QWidget()
            layout = QVBoxLayout(panel)
            layout.setContentsMargins(0, 14, 0, 0)
            layout.setSpacing(10)
            self.tabs.addTab(panel, name)
            return layout

        def group(layout, name):
            card = QGroupBox(name)
            layout.addWidget(card)
            return QVBoxLayout(card)

        def choice(label, callback):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(callback)
            return btn

        wardrobe = page("Wardrobe")
        appearance = page("Appearance")
        timers = page("Timers")
        desktop = page("Desktop")
        reminder_page = page("Reminders")
        self.tabs.setCurrentIndex(1)
        for index in range(self.tabs.count()):
            shortcut = f"Ctrl+{index + 1}"
            self.tabs.setTabToolTip(index, shortcut)
            QShortcut(shortcut, self, activated=lambda i=index: self.open_tab(i))
        QShortcut("Escape", self, activated=self.hide)

        def hint(layout, text):
            label = QLabel(text)
            label.setObjectName("hint")
            label.setWordWrap(True)
            layout.addWidget(label)
            return label

        def command(layout, title, callback):
            button = QPushButton(title)
            button.clicked.connect(callback)
            layout.addWidget(button)
            return button

        self.acc_buttons = []
        hats = group(wardrobe, "Headwear")
        for key, info in ACCESSORIES.items():
            btn = choice(info["name"], lambda checked, k=key: self.set_accessory(k))
            btn.setMinimumHeight(49)
            btn.setToolTip(info["desc"])
            icon = QPixmap(54, 44)
            icon.fill(Qt.GlobalColor.transparent)
            p = QPainter(icon)
            rows = info["sprite"]
            if rows:
                for y, row in enumerate(rows):
                    for x, ch in enumerate(row):
                        if ch != ".":
                            p.fillRect(27 - len(row)*3//2 + x*3, 22 - len(rows)*3//2 + y*3,
                                       3, 3, info["colors"][ch])
            else:
                p.setPen(QColor("#b2afca"))
                p.drawEllipse(17, 12, 20, 20)
                p.drawLine(20, 29, 34, 15)
            p.end()
            btn.setIcon(QIcon(icon))
            btn.setIconSize(icon.size())
            hats.addWidget(btn)
            self.acc_buttons.append((btn, key))
        note = QLabel("Hats come off during music, typing and stretches.")
        note.setObjectName("hint")
        wardrobe.addWidget(note)
        wardrobe.addStretch()
        self.update_wardrobe_buttons_ui()

        modes = group(appearance, "Rendering mode")
        choices = QHBoxLayout()
        modes.addLayout(choices)
        self.sheet_button = QPushButton("Sprite Sheet")
        self.generator_button = QPushButton("Particle Generator")
        for button in (self.sheet_button, self.generator_button):
            button.setCheckable(True)
            button.setAutoExclusive(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            choices.addWidget(button)
        self.sheet_button.setEnabled(self.pet.atlas is not None)
        if self.pet.atlas is None:
            self.sheet_button.setAccessibleDescription("No sprite sheets could be loaded.")
            hint(modes, "Sprite sheets unavailable. Check the sprites folder.")
        self.sheet_button.setChecked(self.pet.uses_sheet())
        self.generator_button.setChecked(not self.pet.uses_sheet())

        colors = group(appearance, "Companion")
        self.coat_group = colors.parentWidget()
        self.characters = QWidget()
        buttons = QHBoxLayout(self.characters)
        buttons.setContentsMargins(0, 0, 0, 0)
        self.character_buttons = {}
        for key, name in SPRITE_CHARACTERS.items():
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setEnabled(self.pet.atlases[key] is not None)
            if not btn.isEnabled():
                btn.setText(name + " (missing)")
                btn.setAccessibleDescription("This companion's sprite sheet could not be loaded.")
            btn.setChecked(self.pet.atlas is not None and self.pet.atlas is self.pet.atlases[key])
            btn.clicked.connect(lambda checked, k=key: self.set_character(k))
            buttons.addWidget(btn)
            self.character_buttons[key] = btn
        colors.addWidget(self.characters)
        self.pose_preview = QLabel()
        self.pose_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        colors.addWidget(self.pose_preview)
        grid = QGridLayout()
        colors.addLayout(grid)
        self.preset_buttons = []
        for i, (key, info) in enumerate(COAT_PRESETS.items()):
            btn = choice(info["name"], lambda checked, k=key: self.set_coat_preset(k))
            btn.setToolTip(info["desc"])
            btn.setStyleSheet(f"QPushButton {{border-bottom:4px solid {info['hex']}; padding:5px;}}"
                              "QPushButton:checked {border-bottom-color:#95ecd6;}")
            grid.addWidget(btn, i//4, i%4)
            self.preset_buttons.append((btn, key, info["hex"]))
        self.update_preset_buttons_ui()
        self.pose_preview.setAccessibleName("Idle, purring, typing, sleeping and music poses")
        self.sheet_button.toggled.connect(self.set_render_mode)
        sizes = group(appearance, "Desktop size")
        row = QHBoxLayout()
        sizes.addLayout(row)
        self.size_buttons = []
        for factor, name in enumerate(("Small", "Medium", "Large"), 2):
            btn = choice(name, lambda checked, f=factor: self.set_size(f))
            row.addWidget(btn)
            self.size_buttons.append((btn, factor))
        self.update_size_buttons_ui()

        reactions = group(appearance, "Reactions")
        row = QHBoxLayout()
        reactions.addLayout(row)
        self.typing_cb = QCheckBox("Typing")
        self.typing_cb.setChecked(self.pet.settings.get("react_to_typing", True))
        self.typing_cb.toggled.connect(self.on_typing_changed)
        row.addWidget(self.typing_cb)
        self.scroll_cb = QCheckBox("Paper roll on scroll")
        self.scroll_cb.setChecked(self.pet.settings.get("react_to_scroll", True))
        self.scroll_cb.toggled.connect(self.on_scroll_changed)
        row.addWidget(self.scroll_cb)
        self.pet_cb = QCheckBox("Interactive petting")
        self.pet_cb.setToolTip("Move side to side over the forehead or chin. Click the nose to boop.")
        self.pet_cb.toggled.connect(self.pet.toggle_sprite_petting)
        reactions.addWidget(self.pet_cb)
        self.play_cb = QCheckBox("Particle play")
        self.play_cb.toggled.connect(self.pet.toggle_particle_play)
        reactions.addWidget(self.play_cb)
        self.play_hint = hint(reactions, "")
        appearance.addStretch()

        visibility = group(desktop, "Window")
        self.pin_cb = QCheckBox("Always on top")
        self.pin_cb.toggled.connect(self.pet.toggle_pin)
        pins = QHBoxLayout()
        visibility.addLayout(pins)
        pins.addWidget(self.pin_cb)
        self.fullscreen_cb = QCheckBox("Hide in fullscreen")
        self.fullscreen_cb.setChecked(self.pet.settings["hide_fullscreen"])
        self.fullscreen_cb.setToolTip("Hide only when a fullscreen app is on the companion’s display.")
        self.fullscreen_cb.toggled.connect(self.pet.set_auto_hide)
        pins.addWidget(self.fullscreen_cb)
        self.quiet_cb = QCheckBox("Distraction-free mode")
        self.quiet_cb.setToolTip("Hide until turned off or Nyx quits. Timers continue silently.")
        self.quiet_cb.toggled.connect(self.pet.set_quiet)
        visibility.addWidget(self.quiet_cb)
        hint(visibility, "Timers continue silently while the companion is hidden.")
        self.bring_button = command(visibility, "Bring to main screen", self.pet.bring_back)
        self.bring_button.setAccessibleDescription("Also exits distraction-free mode.")

        seating = group(desktop, "Edge sitting")
        self.edge_cb = QCheckBox("Snap to window tops and the desktop edge")
        self.edge_cb.toggled.connect(self.pet.set_edge_sitting)
        seating.addWidget(self.edge_cb)
        hint(seating, "Drop a sprite near a window’s top edge to follow it. Hold Shift when dropping to place freely.")
        self.sit_button = command(seating, "Sit at bottom of desktop", self.pet.sit_at_bottom)

        alerts = group(desktop, "Alerts and messages")
        self.mute_cb = QCheckBox("Mute timer and reminder sounds")
        self.mute_cb.toggled.connect(self.set_mute)
        alerts.addWidget(self.mute_cb)
        self.note_label = QLabel()
        self.note_label.setTextFormat(Qt.TextFormat.PlainText)
        alerts.addWidget(self.note_label)
        actions = QHBoxLayout()
        alerts.addLayout(actions)
        self.note_button = command(actions, "Pin message...", self.pet.prompt_pinned_message)
        self.clear_button = command(actions, "Clear message", self.pet.clear_pinned_message)
        hint(desktop, "Ctrl+1–5 switches tabs. Tab moves focus, arrows change choices, Space selects and Esc closes Settings.")
        desktop.addStretch()

        def interval(layout, label, key, handler):
            line = QHBoxLayout()
            caption = QLabel(label)
            line.addWidget(caption)
            line.addStretch()
            spin = QSpinBox()
            caption.setBuddy(spin)
            spin.setAccessibleName(label + " in minutes")
            spin.setRange(0 if "interval" in key else 1, 999)
            spin.setSuffix(" min")
            spin.setSpecialValueText("Off" if spin.minimum() == 0 else "")
            spin.setValue(self.pet.settings[key])
            spin.valueChanged.connect(handler)
            line.addWidget(spin)
            layout.addLayout(line)
            return spin

        breaks = group(timers, "Wellbeing")
        self.stretch_spin = interval(breaks, "Stretch break", "stretch_interval_min", self.on_stretch_changed)
        self.stretch_button = test = QPushButton("Try stretch")
        test.clicked.connect(self.pet.trigger_stretch)
        breaks.itemAt(0).layout().insertWidget(1, test)
        self.water_spin = interval(breaks, "Drink water", "water_interval_min", self.on_water_changed)
        focus = group(timers, "Pomodoro")
        self.pomo_cb = QCheckBox("Enable focus sessions")
        self.pomo_cb.setChecked(self.pet.settings["pomodoro_enabled"])
        self.pomo_cb.toggled.connect(self.on_pomo_cb_changed)
        focus.addWidget(self.pomo_cb)
        self.pomo_f_spin = interval(focus, "Focus", "pomo_focus_min", self.on_pomo_f_changed)
        self.pomo_b_spin = interval(focus, "Break", "pomo_break_min", self.on_pomo_b_changed)
        controls = QHBoxLayout()
        focus.addLayout(controls)
        self.start_button = command(controls, "Start focus", self.pet.toggle_alarm)
        self.task_button = command(controls, "Start with task...", self.pet.set_pomodoro_task)
        self.focus_hint = hint(focus, "Enable focus sessions to start the timer.")
        self.reminders = ReminderManager(self.pet)
        reminder_page.addWidget(self.reminders)
        self.reminder_tab = self.tabs.indexOf(reminder_page.parentWidget())
        self.manage_button = command(timers, "Manage reminders...", self.open_reminders)
        timers.addStretch()
        self.preview_timer = QTimer(self)
        self.preview_timer.timeout.connect(self.refresh_scene)
        self.preview_key = None
        self.update_render_controls()
        self.sync_controls()

    def open_tab(self, index):
        self.tabs.setCurrentIndex(index)
        self.tabs.tabBar().setFocus(Qt.FocusReason.ShortcutFocusReason)

    def open_reminders(self):
        self.open_settings()
        self.open_tab(self.reminder_tab)
        self.reminders.message.setFocus()

    def open_settings(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.open_tab(self.tabs.currentIndex())

    def set_mute(self, enabled):
        self.pet.settings["mute_alerts"] = enabled
        self.pet.save_and_apply_settings()

    def sync_controls(self):
        pet = self.pet
        settings = pet.settings
        sheet = pet.uses_sheet()
        enabled = settings["pomodoro_enabled"]
        for control, value in (
            (self.pin_cb, settings["always_on_top"]),
            (self.fullscreen_cb, settings["hide_fullscreen"]),
            (self.play_cb, settings["particle_play"]),
            (self.pet_cb, settings["sprite_petting"]),
            (self.edge_cb, settings["edge_sitting"]),
            (self.mute_cb, settings["mute_alerts"]),
            (self.pomo_cb, enabled),
            (self.quiet_cb, pet.quiet),
        ):
            with QSignalBlocker(control):
                control.setChecked(value)
        self.play_cb.setEnabled(not sheet)
        self.play_cb.setVisible(not sheet)
        self.edge_cb.setEnabled(sheet)
        self.sit_button.setEnabled(sheet and settings["edge_sitting"])
        self.pet_cb.setVisible(sheet)
        self.pet_cb.setEnabled(sheet)
        self.play_hint.setVisible(True)
        self.play_hint.setText("Particle play allows head rubs and scroll reactions."
                               if settings["particle_play"] else "Turn on Particle play to use paper roll on scroll.")
        if sheet:
            self.play_hint.setText(self.pet_cb.toolTip() if settings["sprite_petting"]
                                   else "Click to purr. Drag to move your companion.")
        self.scroll_cb.setEnabled(sheet or settings["particle_play"])
        self.scroll_cb.setAccessibleDescription("" if self.scroll_cb.isEnabled() else self.play_hint.text())
        self.start_button.setText("Stop session" if pet.pomo_active else "Start focus")
        self.task_button.setText("Restart with task..." if pet.pomo_active else "Start with task...")
        self.focus_hint.setVisible(not enabled)
        for button in (self.start_button, self.task_button):
            button.setEnabled(enabled)
            button.setAccessibleDescription("" if enabled else self.focus_hint.text())
        note = pet.pinned_message
        self.note_label.setText(self.fontMetrics().elidedText(note or "No pinned message", Qt.TextElideMode.ElideRight, 370))
        self.note_label.setAccessibleName(note or "No pinned message")
        self.note_label.setToolTip(note)
        self.note_button.setText("Edit message..." if note else "Pin message...")
        self.clear_button.setEnabled(bool(note))
        pet.sync_tray()


    def update_storage_status(self):
        store = self.pet.store
        if store.error:
            label = "Read-only · Details" if store.read_only else "Not saved · Retry"
        else:
            label = store.notice or "Open settings folder"
        self.storage.setText(label)
        self.storage.setToolTip(f"{store.error or 'Changes save automatically'}\n{store.path}")

    def storage_action(self):
        store = self.pet.store
        if store.error and not store.read_only and self.pet.save_and_apply_settings():
            return
        if store.error:
            QMessageBox.warning(self, "Nyx settings",
                f"Changes are only available for this session.\n\n{store.error}\n\n"
                f"Check available space and write access to {store.path.parent}. "
                "If the profile is read-only, restart Nyx after fixing the problem.")
        elif store.path.parent.is_dir():
            store.notice = ""
            self.update_storage_status()
            try:
                os.startfile(store.path.parent)
            except OSError as exc:
                QMessageBox.warning(self, "Cannot open settings folder", str(exc))

    def refresh_scene(self):
        # Keep render timing, accessories and the preview in sync with the desktop.
        pet = self.pet
        if self.isMinimized():
            return
        size = self.scene.size()
        if self.preview_key == (pet.paint_serial, size):
            return
        sheet = pet.uses_sheet()
        name = next((SPRITE_CHARACTERS[k] for k, a in pet.atlases.items()
                     if a is pet.atlas), "Nyx") if sheet else "Nyx"
        caption = "Sprite Sheet" if sheet else "Particle Generator"
        self.scene.setAccessibleName(f"{name} preview, {caption}")
        self.scene.setPixmap(preview_scene(pet, size, name, caption))
        self.preview_key = pet.paint_serial, size

    def showEvent(self, event):
        super().showEvent(event)
        self.preview_key = None
        self.preview_timer.start(66)
        self.refresh_scene()

    def hideEvent(self, event):
        self.preview_timer.stop()
        self.scene.clear()
        super().hideEvent(event)

    def on_scroll_changed(self, enabled):
        self.pet.settings["react_to_scroll"] = enabled
        self.pet.play = ParticlePlay()
        self.pet.save_and_apply_settings()


    def set_accessory(self, acc_key):
        self.pet.settings["accessory"] = acc_key
        self.update_wardrobe_buttons_ui()
        self.pet.save_and_apply_settings()
        self.pet.update()

    def update_wardrobe_buttons_ui(self):
        for btn, key in self.acc_buttons:
            btn.setChecked(key == self.pet.settings.get("accessory", "none"))

    def set_size(self, factor):
        self.pet.settings["scale_factor"] = factor
        self.pet.scale_factor = factor
        self.pet.restore_position()
        self.update_size_buttons_ui()
        self.pet.save_and_apply_settings()
        self.pet.update()

    def update_size_buttons_ui(self):
        for btn, factor in self.size_buttons:
            btn.setChecked(factor == round(self.pet.scale_factor))

    def update_render_controls(self):
        sheet = self.pet.uses_sheet()
        self.coat_group.setTitle("Companion" if sheet else "Cat coat")
        self.characters.setVisible(sheet)
        if sheet:
            encoded, data = self.pet.atlas
            image = decode_sheet(encoded)
            strip = QPixmap(350, 70)
            strip.fill(Qt.GlobalColor.transparent)
            painter = QPainter(strip)
            for i, name in enumerate(("IDLE", "PURRING", "TYPING", "SLEEPING", "VIBING")):
                row = data["animations"][name]["row"]
                painter.drawPixmap(QRect(i * 70 - 2, -2, 74, 74), image, QRect(0, row * 80, 80, 80))
            painter.end()
            self.pose_preview.setPixmap(strip)
        self.pose_preview.setVisible(sheet)
        for btn, _, _ in self.preset_buttons:
            btn.setVisible(not sheet)

    def set_character(self, key):
        self.character_buttons[key].setChecked(True)
        self.pet.atlas = self.pet.atlases[key]
        self.pet.settings["sprite_character"] = key
        self.pet.sheet_cache.clear()
        self.set_render_mode(True)

    def set_render_mode(self, sheet):
        with QSignalBlocker(self.sheet_button):
            (self.sheet_button if sheet else self.generator_button).setChecked(True)
        self.pet.play = ParticlePlay()
        self.pet.cat = ParticleCat()
        self.pet.hearts.clear()
        self.pet.music_notes.clear()
        self.pet.sleeping_zzzs.clear()
        self.pet.settings["render_mode"] = "sheet" if sheet else "particles"
        self.pet.reset_behavior()
        self.pet.restore_position()
        self.pet.sprite_state = None
        self.pet.sleep_progress = None
        self.pet.landing_cushion_frames = 0
        self.pet.strike_tick = None
        self.update_render_controls()
        self.pet.save_and_apply_settings()
        self.pet.update()

    def on_typing_changed(self, val):
        self.pet.settings["react_to_typing"] = bool(val)
        self.pet.save_and_apply_settings()

    def set_coat_preset(self, preset_key):
        if preset_key not in COAT_PRESETS:
            return
        preset = COAT_PRESETS[preset_key]
        self.pet.settings["coat_preset"] = preset_key
        for channel in "rgb":
            self.pet.settings["matrix_" + channel] = preset[channel]
            self.pet.settings["matrix_nose_" + channel] = preset["nose_" + channel]
        self.update_preset_buttons_ui()
        self.pet.save_and_apply_settings()
        self.pet.update()

    def update_preset_buttons_ui(self):
        preset = self.pet.settings.get("coat_preset", "black")
        for btn, key, _ in self.preset_buttons:
            btn.setChecked(key == ("slate" if preset == "charcoal" else preset))

    def on_stretch_changed(self, val):
        self.pet.settings["stretch_interval_min"] = val
        self.pet.save_and_apply_settings()
        
    def on_water_changed(self, val):
        self.pet.settings["water_interval_min"] = val
        self.pet.save_and_apply_settings()

    def on_pomo_cb_changed(self, val):
        enabled = bool(val)
        self.pet.settings["pomodoro_enabled"] = enabled
        if not enabled:
            self.pet.pomo_active = False
            self.pet.pomo_seconds = 0
            self.pet.pomo_mode = "focus"
            self.pet.update()
        self.pet.save_and_apply_settings()

    def on_pomo_f_changed(self, val):
        self.pet.settings["pomo_focus_min"] = val
        self.pet.save_and_apply_settings()

    def on_pomo_b_changed(self, val):
        self.pet.settings["pomo_break_min"] = val
        self.pet.save_and_apply_settings()


class MonitorThread(QThread):
    input_activity = pyqtSignal()
    typing_activity = pyqtSignal()
    wheel_activity = pyqtSignal(int)
    active_window = pyqtSignal(str)
    spotify_status = pyqtSignal(bool)
    track_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = True
        self._mouse_listener = None
        self._keyboard_listener = None

    def stop(self):
        self._running = False
        try:
            if self._mouse_listener:
                self._mouse_listener.stop()
            if self._keyboard_listener:
                self._keyboard_listener.stop()
        except Exception:
            pass
        self.wait(1500)

    def run(self):
        last_move_time = 0.0

        def on_move(x, y):
            nonlocal last_move_time
            now = time.time()
            if now - last_move_time >= 0.5:
                last_move_time = now
                self.input_activity.emit()
        
        def on_click(x, y, button, pressed):
            self.input_activity.emit()
            
        def on_press(key):
            self.input_activity.emit()
            self.typing_activity.emit()
        
        def on_scroll(x, y, dx, dy):
            if dy:
                self.wheel_activity.emit(int(dy))

        self._mouse_listener = mouse.Listener(on_move=on_move, on_click=on_click, on_scroll=on_scroll)
        self._keyboard_listener = keyboard.Listener(on_press=on_press)
        
        self._mouse_listener.start()
        self._keyboard_listener.start()
        
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        psapi = ctypes.windll.psapi
        
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        last_track = ""
        
        while self._running:
            try:
                hwnd = user32.GetForegroundWindow()
                title = ""
                if hwnd:
                    buf = ctypes.create_unicode_buffer(512)
                    user32.GetWindowTextW(hwnd, buf, 512)
                    title = buf.value
                
                # Fallback to PyGetWindow if empty
                if not title:
                    try:
                        window = gw.getActiveWindow()
                        if window and window.title:
                            title = window.title
                    except Exception:
                        pass
                
                self.active_window.emit(title.lower() if title else "")
                
                detected_track = ""
                is_spotify = False
                
                # 1. Enumerate top-level windows to check if Spotify is actively playing (even in background)
                def enum_spotify_cb(w_hwnd, lparam):
                    nonlocal detected_track, is_spotify
                    try:
                        if user32.IsWindowVisible(w_hwnd):
                            w_pid = ctypes.c_ulong(0)
                            user32.GetWindowThreadProcessId(w_hwnd, ctypes.byref(w_pid))
                            h_p = kernel32.OpenProcess(0x0410, False, w_pid)
                            if h_p:
                                p_name = ctypes.create_unicode_buffer(260)
                                psapi.GetModuleBaseNameW(h_p, None, p_name, ctypes.sizeof(p_name))
                                kernel32.CloseHandle(h_p)
                                if p_name.value.lower() == "spotify.exe":
                                    length = user32.GetWindowTextLengthW(w_hwnd)
                                    if length > 0:
                                        t_buf = ctypes.create_unicode_buffer(length + 1)
                                        user32.GetWindowTextW(w_hwnd, t_buf, length + 1)
                                        val = t_buf.value.strip()
                                        if val and not val.lower().startswith("spotify") and not val.lower().startswith("gdi+"):
                                            is_spotify = True
                                            detected_track = val
                                            return False # found playing track, stop enumeration
                    except Exception:
                        pass
                    return True

                try:
                    user32.EnumWindows(WNDENUMPROC(enum_spotify_cb), 0)
                except Exception:
                    pass

                # 2. If Spotify wasn't playing track, check active window for media players (YouTube Music, SoundCloud, Apple Music, Tidal)
                if not detected_track and title:
                    lower_t = title.lower()
                    if any(m in lower_t for m in ["youtube music", "soundcloud", "apple music", "tidal", "deezer"]):
                        cleaned = title
                        for b in [' - Google Chrome', ' - Mozilla Firefox', ' - Brave', ' - Microsoft Edge', ' - Opera']:
                            if cleaned.endswith(b):
                                cleaned = cleaned[:-len(b)].strip()
                        for s in [' - YouTube Music', ' - Apple Music', ' - SoundCloud', ' - Tidal', ' - Spotify']:
                            if cleaned.endswith(s):
                                cleaned = cleaned[:-len(s)].strip()
                        if cleaned and not cleaned.lower().startswith("youtube music"):
                            detected_track = cleaned

                self.spotify_status.emit(is_spotify)

                # 3. Track change bubble notification
                if detected_track:
                    if detected_track != last_track:
                        last_track = detected_track
                        self.track_changed.emit(detected_track)
                else:
                    if last_track:
                        last_track = ""
            except Exception:
                pass
            time.sleep(1)


class PetWidget(QWidget):
    def __init__(self, *, monitor_input=True):
        super().__init__()
        
        self.store = profile_store()
        self.settings = self.store.load()
        selected = self.settings.get("sprite_character")
        # Validate the selected sheet last so its pixels remain in the cache.
        order = sorted(SPRITE_CHARACTERS, key=lambda key: key == selected)
        self.atlases = {key: self.load_atlas(key) for key in order}
        self.atlas = self.atlases.get(selected) if isinstance(selected, str) else None
        if self.atlas is None:
            self.atlas = next((atlas for atlas in self.atlases.values() if atlas), None)
        self.sprite_state = None
        self.sleep_progress = None
        self.strike_tick = None
        self.lift_paws = False
        self.reset_behavior()
        self.sheet_cache = {}
        self.play = ParticlePlay()
        self.cat = ParticleCat()
        self.stretch_start = 0
        
        # State variables
        self.state = "IDLE"
        self.idle_time = 0
        self.SLEEP_THRESHOLD = 30 # Sleep after 30s of inactivity
        
        self.is_dragging = False
        self.is_petting = False
        self.drag_vx = 0.0
        self.drag_vy = 0.0
        self.wobble_angle = 0.0
        self.wobble_vel = 0.0
        self.lift_offset = 0.0
        self.current_stretch_rows = 0.0
        self.last_drag_pos = QPoint()
        self.is_blinking = False
        self.blink_timer = 250
        self.blink_duration = 0
        self.hearts = []
        self.sleeping_zzzs = []
        self.music_notes = []
        self.drag_has_started = False
        self._press_active = False
        self.mouse_press_pos = None
        self.tick_count = 0
        self.paint_serial = 0
        self.last_pose = None
        self.last_cursor = None
        self.sprite_paw = 0
        
        self.active_app_state = ""
        self.is_typing = False
        self.typing_timer = 0
        self.typing_heat = 0.0
        self.keystroke_times = []
        self.current_wpm = 0.0
        self.is_angry = False
        self.is_listening_to_music = False
        
        self.bubble_interactive_rect = QRect()
        self.track_bubble_message = None
        self._track_bubble_timer = QTimer(self)
        self._track_bubble_timer.setSingleShot(True)
        self._track_bubble_timer.timeout.connect(self.clear_track_bubble)
        self._purr_timer = QTimer(self)
        self._purr_timer.setSingleShot(True)
        self._purr_timer.timeout.connect(self.reset_to_idle)
        self.landing_cushion_frames = 0
        self.waking_frames = 0
        
        # Phase 4 Productivity states
        self.pinned_message = ""
        self.current_task = ""
        self.pomo_active = False
        self.pomo_mode = "focus"
        self.pomo_seconds = 0
        self.stretch_timer = 0
        self.water_timer = 0
        
        # Phase 5 Sprite states
        self.scale_factor = self.settings["scale_factor"]
        self.detector = WindowEdges()
        self.perched = False
        self.attachment = None
        self.seat_motion = None
        self.follow_until = 0
        self.quiet = self.fullscreen = self.suppressed = False
        self.clear_samples = 0
        self.pending = self.settings.setdefault("pending_alerts", [])
        if "_session" in self.settings:
            self.pinned_message, self.current_task, self.pomo_mode, self.pomo_seconds = (
                recover_session(self.settings, time.time()))
            self.pomo_active = self.pomo_seconds > 0
            self.store.notice = "Recovered previous session"
            self.save_and_apply_settings()
        
        self.settings_window = SettingsWindow(self)
        self.initUI()
        
        # Fixed-step simulation with adaptive presentation.
        self.anim_timer = QTimer(self)
        self.anim_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.anim_timer.timeout.connect(self.animate)
        self.last_step_ns = time.monotonic_ns()
        self.anim_timer.start(20)
        
        # One second logic timer
        self.logic_timer = QTimer(self)
        self.logic_timer.timeout.connect(self.update_logic)
        self.logic_timer.start(1000)

        self.visibility_timer = QTimer(self)
        self.visibility_timer.timeout.connect(self.check_fullscreen)
        self.visibility_timer.start(350)
        
        # Start monitoring thread
        self.monitor = MonitorThread()
        self.monitor.input_activity.connect(self.on_input_activity)
        self.monitor.typing_activity.connect(self.on_typing_activity)
        self.monitor.wheel_activity.connect(self.on_wheel)
        self.monitor.active_window.connect(self.on_active_window)
        self.monitor.spotify_status.connect(self.on_spotify_status)
        self.monitor.track_changed.connect(self.on_track_changed)
        if monitor_input:
            self.monitor.start()

    def cleanup(self):
        if self.settings.pop("_session", None) is not None or self.store.error:
            self.store.save(self.settings)
        for t_attr in ('anim_timer', 'logic_timer', '_purr_timer', '_track_bubble_timer', 'display_timer', 'visibility_timer'):
            t = getattr(self, t_attr, None)
            if t:
                t.stop()
        if hasattr(self, 'monitor') and self.monitor:
            self.monitor.stop()

    def save_and_apply_settings(self):
        session = {}
        if self.pinned_message:
            session["note"] = self.pinned_message
        if self.pomo_active:
            session.update(task=self.current_task, mode=self.pomo_mode,
                           end=time.time() + self.pomo_seconds)
        if session:
            self.settings["_session"] = session
        else:
            self.settings.pop("_session", None)
        failed = bool(self.store.error)
        saved = self.store.save(self.settings)
        if hasattr(self, "settings_window"):
            self.settings_window.sync_controls()
            self.settings_window.preview_key = None
            self.settings_window.update_storage_status()
            if not saved and not failed and not self.suppressed:
                self._show_temp_bubble("Changes not saved. Open Settings to retry.", 6000)
        return saved

    def initUI(self):
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.resize(500, 440)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clearMask()
        self.apply_window_flags()
        self.setupTray()
        self.display_timer = QTimer(self)
        self.display_timer.setSingleShot(True)
        self.display_timer.setInterval(250)
        self.display_timer.timeout.connect(self.restore_position)
        for screen in QApplication.screens():
            self.watch_screen(screen)
        app = QApplication.instance()
        app.screenAdded.connect(self.watch_screen)
        app.screenRemoved.connect(self.schedule_restore)
        app.primaryScreenChanged.connect(self.schedule_restore)
        self.display_timer.stop()
        self.restore_position()

    def watch_screen(self, screen):
        screen.availableGeometryChanged.connect(self.schedule_restore)
        screen.geometryChanged.connect(self.schedule_restore)
        self.schedule_restore()

    def schedule_restore(self, *_):
        self.display_timer.start()

    def pet_center(self):
        return QPoint(self.width() // 2, self.height() // 2)

    def leave_edge(self):
        self.attachment = self.seat_motion = None
        self.follow_until = 0
        self.perched = False

    def set_edge_sitting(self, enabled):
        self.settings["edge_sitting"] = enabled
        if not enabled and self.perched:
            self.settle_position(self.pos() + self.pet_center())
            self.update()
        else:
            self.save_and_apply_settings()

    def sit_at_bottom(self):
        if not self.uses_sheet() or not self.settings["edge_sitting"] or self.is_dragging:
            return
        point = self.pos() + self.pet_center()
        screen = QApplication.screenAt(point) or QApplication.primaryScreen()
        if screen:
            target = placement.desktop_seat(point, screen.availableGeometry(), self.scale_factor)
            self.start_seat(screen, target)

    def start_seat(self, screen, target, attachment=None):
        self.attachment = attachment
        self.landing_cushion_frames = 0
        self.perched = True
        origin = self.pos() + self.pet_center()
        duration = min(24, 6 + (target-origin).manhattanLength()//32)
        self.seat_motion = (self.tick_count, duration, origin, target)
        # Save a desktop fallback only. A window handle cannot survive relaunch.
        saved = placement.remember(placement.constrain(target, screen.availableGeometry(),
                                                       self.scale_factor), screen, self.scale_factor)
        saved["bottom"] = True
        self.settings["position"] = saved
        self.save_and_apply_settings()

    def drop_at_edge(self, point):
        screen = QApplication.screenAt(point)
        if not screen or not self.uses_sheet() or not self.settings["edge_sitting"]:
            return False
        area = screen.availableGeometry()
        scale = self.scale_factor
        if point.y()+16*scale >= area.bottom()+1-8*scale:
            self.start_seat(screen, placement.desktop_seat(point, area, scale))
            return True
        found = self.detector.find(point, screen, scale)
        if not found:
            return False
        attachment, target = found
        self.start_seat(screen, target, attachment)
        return True

    def follow_seat(self):
        if self.attachment:
            target = self.detector.follow(self.attachment, QApplication.screens(), self.scale_factor)
            if target is None:
                self.sit_at_bottom()
            elif not self.seat_motion:
                if self.pos()+self.pet_center() != target:
                    self.move(target-self.pet_center())
                    self.follow_until = self.tick_count + 10
                return
        if self.seat_motion:
            start, duration, origin, end = self.seat_motion
            if self.attachment:
                end = target
            u = min(1, (self.tick_count-start)/duration)
            self.move(origin + (end-origin)*(u*u*(3-2*u)) - self.pet_center())
            if u == 1:
                self.seat_motion = None
                self.landing_cushion_frames = 12

    def restore_position(self):
        primary = QApplication.primaryScreen()
        if primary is not None and not self.is_dragging:
            if self.attachment and self.uses_sheet():
                self.follow_seat()
                return
            self.leave_edge()
            saved = self.settings.get("position")
            point = placement.restore(saved, QApplication.screens(), primary, self.scale_factor)
            if (self.uses_sheet() and self.settings["edge_sitting"]
                    and isinstance(saved, dict) and saved.get("bottom") is True):
                screen = QApplication.screenAt(point) or primary
                point = placement.desktop_seat(point, screen.availableGeometry(), self.scale_factor)
                self.perched = True
            self.move(point - self.pet_center())

    def settle_position(self, point):
        self.leave_edge()
        screen = QApplication.screenAt(point) or QApplication.primaryScreen()
        if screen is None:
            return
        point = placement.constrain(point, screen.availableGeometry(), self.scale_factor)
        self.move(point - self.pet_center())
        self.settings["position"] = placement.remember(point, screen, self.scale_factor)
        self.save_and_apply_settings()

    def bring_back(self):
        screen = QApplication.primaryScreen()
        if screen is not None:
            self.set_quiet(False)
            self.settle_position(screen.availableGeometry().center())
            self.check_fullscreen()
            if not self.suppressed:
                self.showNormal()
                self.raise_()

    def set_auto_hide(self, enabled):
        self.settings["hide_fullscreen"] = enabled
        self.check_fullscreen()
        self.save_and_apply_settings()

    def set_quiet(self, enabled):
        self.quiet = enabled
        self.settings_window.sync_controls()
        self.check_fullscreen()

    def check_fullscreen(self):
        if self.is_dragging:
            return
        screen = QApplication.screenAt(self.pos() + self.pet_center())
        auto = self.settings["hide_fullscreen"]
        detected = auto and screen is not None and self.detector.on_screen(screen.geometry().getCoords()[:2])
        # Hide immediately. Require two clear polls before returning after overlays.
        self.clear_samples = 0 if detected else self.clear_samples + 1
        self.fullscreen = detected or (auto and self.fullscreen and self.clear_samples < 2)
        hidden = self.quiet or self.fullscreen
        if hasattr(self, "tray_icon"):
            status = "Distraction-free" if self.quiet else "Fullscreen" if hidden else ""
            self.tray_icon.setToolTip(f"Nyx · {status}" if status else "Nyx")
        if hidden == self.suppressed:
            return
        self.suppressed = hidden
        if hidden:
            if self.behavior:
                self.behavior.interrupt()
                self.touch.reset()
                self.nose_press = False
            self.hide()
            self.anim_timer.stop()
            self.clear_track_bubble()
            self.is_typing = False
            self.typing_timer = 0
            self.play = ParticlePlay()
        else:
            self.show()
            self.last_step_ns = time.monotonic_ns()
            self.anim_timer.start(20)
            self.update()

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.bring_back()

    def setupTray(self):
        self.tray_icon = QSystemTrayIcon(QApplication.instance())
        icon_path = os.path.join(RESOURCE_DIR, "cat.ico")
        if not os.path.exists(icon_path):
            icon_path = os.path.join(APP_DIR, "cat.ico")
        if os.path.exists(icon_path):
            cat_icon = QIcon(icon_path)
            self.tray_icon.setIcon(cat_icon)
            self.setWindowIcon(cat_icon)
        else:
            icon = self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)
            self.tray_icon.setIcon(icon)
        
        self.tray_icon.activated.connect(self.tray_activated)
        self.tray_bindings = []
        window = self.settings_window

        def mirror(menu, button):
            # Use the same click path, including exclusivity and disabled states.
            action = menu.addAction(button.text())
            action.setCheckable(button.isCheckable())

            def activate():
                button.click()
                self.sync_tray()

            action.triggered.connect(activate)
            self.tray_bindings.append((button, action))
            return action

        tray_menu = QMenu(self)
        tray_menu.setStyleSheet("""
            QMenu {
                background-color: #1e1e28;
                color: #e4e4ed;
                border: 1px solid #36364c;
                border-radius: 8px;
                padding: 6px;
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #5c6bc0;
                color: #ffffff;
            }
            QMenu::item:disabled {color:#9898af;}
            QMenu::separator {
                height: 1px;
                background-color: #313145;
                margin: 4px 6px;
            }
        """)
        tray_menu.addAction("&Settings...", window.open_settings)
        mirror(tray_menu, window.bring_button)
        self.quiet_action = mirror(tray_menu, window.quiet_cb)
        self.pin_action = mirror(tray_menu, window.pin_cb)
        self.fullscreen_action = mirror(tray_menu, window.fullscreen_cb)
        self.sit_action = mirror(tray_menu, window.sit_button)
        tray_menu.addSeparator()

        appearance = tray_menu.addMenu("&Appearance")
        self.sprite_mode_action = mirror(appearance, window.sheet_button)
        self.generator_action = mirror(appearance, window.generator_button)
        self.character_menu = appearance.addMenu("Companion")
        self.character_actions = {key: mirror(self.character_menu, button)
                                  for key, button in window.character_buttons.items()}
        self.coat_menu = appearance.addMenu("Cat coat")
        self.tray_coat_actions = {key: mirror(self.coat_menu, button)
                                  for button, key, _ in window.preset_buttons}
        sizes = appearance.addMenu("Desktop size")
        self.size_actions = {factor: mirror(sizes, button) for button, factor in window.size_buttons}
        wardrobe = tray_menu.addMenu("&Wardrobe")
        self.tray_wardrobe_actions = {key: mirror(wardrobe, button) for button, key in window.acc_buttons}

        reactions = tray_menu.addMenu("&Reactions")
        self.typing_action = mirror(reactions, window.typing_cb)
        self.scroll_action = mirror(reactions, window.scroll_cb)
        self.edge_action = mirror(reactions, window.edge_cb)
        self.play_action = mirror(reactions, window.play_cb)
        self.pet_action = mirror(reactions, window.pet_cb)
        tray_menu.addSeparator()
        focus = tray_menu.addMenu("&Pomodoro")
        self.pomo_action = mirror(focus, window.pomo_cb)
        self.start_action = mirror(focus, window.start_button)
        self.task_action = mirror(focus, window.task_button)
        mirror(tray_menu, window.manage_button)
        mirror(tray_menu, window.stretch_button)
        self.mute_action = mirror(tray_menu, window.mute_cb)
        self.note_action = mirror(tray_menu, window.note_button)
        self.clear_action = mirror(tray_menu, window.clear_button)
        tray_menu.addSeparator()
        tray_menu.addAction("E&xit Nyx", QApplication.instance().quit)
        self.sync_tray()
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def sync_tray(self):
        if not hasattr(self, "tray_bindings"):
            return
        self.pet_action.setVisible(self.uses_sheet())
        self.coat_menu.setEnabled(not self.uses_sheet())
        self.character_menu.setEnabled(self.uses_sheet())
        for button, action in self.tray_bindings:
            action.setText(button.text())
            action.setEnabled(button.isEnabled())
            if action.isCheckable():
                action.setChecked(button.isChecked())
        if not self.scroll_action.isEnabled():
            self.scroll_action.setText("Paper roll (requires Particle play)")

    def contextMenuEvent(self, event):
        # Allow right-clicking directly on the desktop cat
        if hasattr(self, 'tray_icon') and self.tray_icon.contextMenu():
            self.tray_icon.contextMenu().exec(event.globalPos())



    def apply_window_flags(self):
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if self.settings.get("always_on_top", True):
            flags |= Qt.WindowType.WindowStaysOnTopHint
            
        if self.windowFlags() != flags:
            # Temporarily hide tray to avoid ghosting on Windows
            if hasattr(self, 'tray_icon') and self.tray_icon.isVisible():
                self.tray_icon.hide()
            self.setWindowFlags(flags)
            if hasattr(self, "anim_timer") and not self.suppressed:
                self.show()
            if hasattr(self, 'tray_icon'):
                self.tray_icon.show()

    # --- Productivity Prompts ---
    def set_pomodoro_task(self):
        parent = self.settings_window if self.settings_window.isVisible() else self
        task, ok = QInputDialog.getText(parent, "Set Task", "What are you working on right now?")
        if ok:
            self.current_task = task.strip()
            self.settings["pomodoro_enabled"] = True
            self.pomo_active = True
            self.pomo_mode = "focus"
            self.pomo_seconds = max(1, self.settings.get("pomo_focus_min", 25)) * 60
            self.save_and_apply_settings()
            self.update()

    def toggle_pin(self, checked):
        self.settings["always_on_top"] = checked
        self.save_and_apply_settings()
        self.apply_window_flags()

    def prompt_pinned_message(self):
        parent = self.settings_window if self.settings_window.isVisible() else self
        text, ok = QInputDialog.getText(parent, "Pinned Message", "Enter your reminder:", text=self.pinned_message)
        if ok and text.strip():
            self.pinned_message = text.strip()
            self.save_and_apply_settings()
            self.update()

    def clear_pinned_message(self):
        self.pinned_message = ""
        self.save_and_apply_settings()
        self.update()

    def toggle_alarm(self):
        if not self.settings.get("pomodoro_enabled", False):
            self._show_temp_bubble("Pomodoro is disabled in Settings", 3500)
            return
            
        self.pomo_active = not self.pomo_active
        if self.pomo_active:
            self.pomo_mode = "focus"
            self.pomo_seconds = max(1, self.settings.get("pomo_focus_min", 25)) * 60
        else:
            self.pomo_seconds = 0
            self.pomo_mode = "focus"
        self.save_and_apply_settings()
        self.update()

    def wake_up(self):
        if self.state == "SLEEPING":
            # Time spent asleep must not advance a newly started gesture.
            self.last_step_ns = time.monotonic_ns()
            self.anim_timer.setInterval(20)
            self.state = "WAKING"
            if self.uses_sheet():
                # Reverse from the current crouch, even if interrupted mid-nap.
                if self.sleep_progress is None:
                    self.sleep_progress = 48
                self.waking_frames = max(1, (self.sleep_progress + 1) // 2)
            else:
                self.waking_frames = 15
            self.is_blinking = True
            if hasattr(self, 'sleeping_zzzs'):
                self.sleeping_zzzs.clear()

    # --- Signals ---
    def toggle_sprite_petting(self, enabled):
        self.settings["sprite_petting"] = enabled
        self.nose_press = False
        if self.touch:
            self.touch.reset()
        self.save_and_apply_settings()

    def toggle_particle_play(self, enabled):
        self.settings["particle_play"] = enabled
        self.play = ParticlePlay()
        self.save_and_apply_settings()

    def can_play(self):
        return ((self.uses_sheet() or self.settings.get("particle_play", True))
                and self.state == "IDLE" and not self.mouse_press_pos
                and self.get_current_animation_name() in ("IDLE", "VIBING", "WATCHING"))

    def on_wheel(self, delta):
        if self.suppressed:
            return
        if delta and self.settings.get("react_to_scroll", True) and (
                self.uses_sheet() or self.settings.get("particle_play", True)):
            self.on_input_activity()
            if self.can_play():
                if self.behavior:
                    self.behavior.interrupt()
                    self.touch.reset()
                self.play.scroll(delta)

    def update_play(self):
        if not self.can_play():
            if self.play.previous or self.play.roll:
                self.play = ParticlePlay()
            return
        if self.uses_sheet():
            if self.play.roll:
                self.play.advance_roll()
            return
        pos = self.mapFromGlobal(QCursor.pos())
        size = max(2, int(self.scale_factor))
        x = (pos.x() - self.width() // 2) / size + 14 - self.cat.head_x
        y = (pos.y() - self.height() // 2) / size + 16 - self.cat.head_y
        if self.play.advance(x, y):
            self.start_purring()

    def on_input_activity(self):
        self.idle_time = 0
        if self.state == "SLEEPING":
            self.wake_up()
            self.update()
            
    def update_typing_speed(self, now):
        # A three-second window, with enough samples to ignore short bursts.
        self.keystroke_times = [t for t in self.keystroke_times if now - t <= 3.0]
        count = len(self.keystroke_times)
        duration = now - self.keystroke_times[0] if count else 0
        self.current_wpm = (count / 5) / (duration / 60) if count >= 6 and duration >= 1.2 else 0.0

    def on_typing_activity(self):
        if self.suppressed:
            return
        if not self.settings.get("react_to_typing", True):
            return
        self.idle_time = 0
        if self.state == "SLEEPING":
            self.wake_up()
        if self.uses_sheet():
            self.behavior.typed(self.tick_count)
            self.touch.reset()
        self.lift_paws = not self.is_typing or self.typing_timer <= 4
        self.is_typing = True
        if self.state != "WAKING":
            # Crucial: NEVER blink while typing unless waking up!
            self.is_blinking = False
            self.blink_timer = random.randint(300, 500)
        # Hold keycaps for 24 simulation steps (480 ms).
        self.typing_timer = 24
        self.sprite_paw ^= 1
        self.strike_tick = self.tick_count
        now = time.monotonic()
        self.keystroke_times.append(now)
        self.update_typing_speed(now)
        if self.current_wpm >= 60.0:
            self.is_angry = True
            self.typing_heat = min(1.0, getattr(self, 'typing_heat', 0.0) + 0.15)
        else:
            self.is_angry = False
        
        # Immediately alternate paw on key press for responsive tactile feel
        self.cat.strike = 1 if self.sprite_paw else -1
        self.update()
        
    def play_alarm_sound(self):
        if self.suppressed or self.settings["mute_alerts"]:
            return
        try:
            import winsound
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
        except:
            pass

    def update_active_app_state(self):
        title = getattr(self, 'current_window_title', '').lower()
        
        # 1. Video Watching Detection (YouTube, Twitch, Netflix, Disney+, Anime, Media Players)
        watching_keywords = [
            "youtube", "twitch", "netflix", "disney+", "crunchyroll",
            "prime video", "bilibili", "vlc", "mpv", "media player",
            "potplayer", "hulu", "kick.com"
        ]
        
        # 2. Music Vibing Detection (Spotify, Apple Music, YouTube Music, SoundCloud, Tidal, etc.)
        music_keywords = [
            "spotify", "apple music", "soundcloud", "tidal", "deezer", "pandora", "amazon music"
        ]
        
        is_yt_music = "youtube music" in title or "music.youtube" in title
        is_music = is_yt_music or any(k in title for k in music_keywords) or getattr(self, '_raw_is_spotify', False)
        is_watching = not is_yt_music and any(k in title for k in watching_keywords)
        
        if is_music:
            self.is_listening_to_music = True
            self.active_app_state = "VIBING"
            self.idle_time = 0
            if self.state == "SLEEPING":
                self.wake_up()
        elif is_watching:
            self.is_listening_to_music = False
            self.active_app_state = "WATCHING"
            self.idle_time = 0
            if self.state == "SLEEPING":
                self.wake_up()
        else:
            self.is_listening_to_music = False
            self.active_app_state = ""

    def on_spotify_status(self, is_spotify):
        self._raw_is_spotify = is_spotify
        self.update_active_app_state()

    def _show_temp_bubble(self, msg, duration_ms=5500):
        if self.suppressed:
            return
        self.track_bubble_message = msg
        self.update()
        self._track_bubble_timer.start(duration_ms)

    def on_track_changed(self, track_name):
        if not track_name:
            return
        
        display_track = track_name.strip()
        if len(display_track) > 34:
            display_track = display_track[:31] + "..."
            
        self._show_temp_bubble(f"🎵 Now Playing:\n{display_track}", 5500)

    def clear_track_bubble(self):
        self.track_bubble_message = None
        self.update()

    def trigger_stretch(self):
        if self.suppressed:
            self.defer_alert("Time to stretch!", recurring=True)
            return
        if getattr(self, 'is_dragging', False):
            return
        if hasattr(self, '_purr_timer') and self._purr_timer:
            self._purr_timer.stop()
        self.is_petting = False
        self.state = "STRETCHING"
        self.idle_time = 0
        self.stretch_start = self.tick_count
        self._show_temp_bubble("Time to stretch! 🐾\nTake a quick break", 5500)

    def on_active_window(self, title):
        self.current_window_title = title.lower()
        self.update_active_app_state()

    def get_current_animation_name(self):
        if self.state == "DRAGGED": return "DRAGGED"
        if self.state == "STRETCHING": return "STRETCHING"
        if hasattr(self, 'is_petting') and self.is_petting: return "PURRING"
        
        is_typing = getattr(self, 'is_typing', False)
        if is_typing:
            return "TYPING"
            
        app_state = getattr(self, 'active_app_state', "")
        if app_state != "":
            return app_state
            
        if self.state == "SLEEPING":
            return "SLEEPING"
            
        if self.state == "WAKING":
            return "IDLE"
            
        return self.state

    # --- Logic Updates ---
    def defer_alert(self, message, recurring=False):
        if recurring and message in self.pending:
            return
        self.pending.append(message)
        self.save_and_apply_settings()

    def update_logic(self):
        if getattr(self, 'active_app_state', '') in ["WATCHING", "VIBING"]:
            self.idle_time = 0
            if self.state == "SLEEPING":
                self.wake_up()
        elif self.state not in ("DRAGGED", "STRETCHING", "PURRING", "WAKING"):
            self.idle_time += 1
            if self.idle_time > self.SLEEP_THRESHOLD and self.state != "SLEEPING":
                self.state = "SLEEPING"
                if self.uses_sheet():
                    self.sleep_progress = 0

        self.settings_window.reminders.deliver_due(datetime.now())

        # Stretch
        s_min = self.settings.get("stretch_interval_min", 0)
        if s_min > 0:
            self.stretch_timer += 1
            if self.stretch_timer >= s_min * 60:
                self.stretch_timer = 0
                self.trigger_stretch()
                self.play_alarm_sound()
                
        # Water
        w_min = self.settings.get("water_interval_min", 0)
        if w_min > 0:
            self.water_timer += 1
            if self.water_timer >= w_min * 60:
                self.water_timer = 0
                self.defer_alert("Drink some water!", recurring=True)
                self.play_alarm_sound()

        # Productivity Logic (Focus -> Break cycle)
        if self.pomo_active:
            if self.pomo_seconds > 0:
                self.pomo_seconds -= 1
            else:
                self.play_alarm_sound()
                if getattr(self, 'pomo_mode', 'focus') == "focus":
                    break_min = self.settings.get("pomo_break_min", 5)
                    if break_min > 0:
                        self.pomo_mode = "break"
                        self.pomo_seconds = break_min * 60
                        if self.suppressed:
                            self.defer_alert("Focus finished. Time for a break.")
                        else:
                            self._show_temp_bubble("⏰ Focus Done!\nTime for a break ☕", 5500)
                            self.save_and_apply_settings()
                    else:
                        self.pomo_active = False
                        self.defer_alert("⏰ POMODORO DONE! ⏰")
                else:
                    self.pomo_active = False
                    self.pomo_mode = "focus"
                    self.defer_alert("⏰ Break Over! Ready to focus!")

    def animate(self):
        # Fixed 20 ms physics, independent of timer jitter and presentation rate.
        # Carry fractional time forward but never replay a long OS suspension.
        now = time.monotonic_ns()
        # Round to the nearest tick so sub-millisecond jitter around a
        # boundary doesn't alternate zero and double steps.
        steps = (now - self.last_step_ns + 10_000_000) // 20_000_000
        if steps <= 0:
            return
        self.last_step_ns += steps * 20_000_000
        for _ in range(min(steps, 5)):
            self.advance_animation()
        self.present_animation()

    def update_animation(self):
        """Advance exactly one simulation frame for manual rendering."""
        self.advance_animation()
        self.present_animation()

    def present_animation(self):
        if (self.attachment or self.seat_motion) and not self.suppressed:
            self.follow_seat()
        name = self.get_current_animation_name()
        sheet = self.uses_sheet()
        cursor = self.mapFromGlobal(QCursor.pos()) if name != "SLEEPING" else None
        if sheet:
            self.update_sheet_action(name, cursor)
        moving = cursor != self.last_cursor
        self.last_cursor = cursor
        calm = (name in ("IDLE", "WATCHING", "SLEEPING") and not self.play.roll
                and not self.sheet_action and not getattr(self, "landing_cushion_frames", 0)
                and self.state != "WAKING" and not self.is_dragging)
        interval = 20
        if (calm and not moving and self.sleep_progress is None and not self.seat_motion
                and self.tick_count >= self.follow_until):
            if sheet and name == "SLEEPING":
                interval = 80
            elif sheet or name == "SLEEPING" or self.idle_time >= 2:
                interval = 40
        if self.anim_timer.interval() != interval:
            self.anim_timer.setInterval(interval)

        # Static sheet frames often span many ticks. Include text changes so
        # timers and reminders still appear between sprite transitions.
        pose = None
        steam = name == "TYPING" and (self.is_angry or self.typing_heat > .40)
        if (sheet and not steam and not self.play.roll and not self.is_dragging
                and name != "DRAGGED" and not getattr(self, "landing_cushion_frames", 0)):
            sprite, frame = self.sheet_pose(name)
            ps = max(2, int(self.scale_factor))
            eyes = self.eye_center(sprite, frame, self.width() // 2 - 20 * ps,
                                   self.height() // 2 - 22 * ps, ps)
            gaze = 4
            if eyes is not None and cursor is not None:
                delta = cursor - eyes
                gaze = self.gaze_direction(delta.x(), delta.y())
            pose = (sprite, frame, gaze, self.hand_pose(sprite), self.pomo_seconds,
                    len(self.pending), self.pending[0] if self.pending else None)
            if pose == self.last_pose:
                return
        self.last_pose = pose
        self.update()

    def advance_animation(self):
        self.tick_count += 1
        if self.sleep_progress is not None:
            if self.state == "SLEEPING":
                self.sleep_progress += 1
                if self.sleep_progress >= 48:
                    self.sleep_progress = None
            elif self.state == "WAKING":
                self.sleep_progress = max(0, self.sleep_progress - (4 if self.is_typing else 2))
                if not self.sleep_progress:
                    self.waking_frames = 1
                    self.sleep_progress = None
            else:
                self.sleep_progress = None
        if (self.state == "SLEEPING" and self.uses_sheet() and not self.is_typing
                and not self.sheet_action and not self.play.roll and not self.keystroke_times
                and not self.typing_heat and not getattr(self, "landing_cushion_frames", 0)):
            return
        self.update_play()
        
        anim_name = self.get_current_animation_name()
        if not self.uses_sheet():
            self.advance_particles(anim_name)
        self.advance_motion(anim_name)

    def advance_particles(self, anim_name):
        if self.hearts or self.is_petting:
            for h in self.hearts:
                h[1] -= h[3]
                h[2] -= 3.5
                h[0] += math.sin(h[1] * 0.12) * 0.6
            self.hearts = [h for h in self.hearts if h[2] > 0]
            
            if self.is_petting and len(self.hearts) < 2 and self.tick_count % 30 == 0:
                self.hearts.append([random.randint(-10, 10), random.randint(-30, -18), 255.0, random.uniform(0.8, 1.3)])

        # Floating Zzzs for SLEEPING state
        if anim_name == "SLEEPING":
            if self.tick_count % 30 == 0:
                self.sleeping_zzzs.append([random.randint(4, 12), random.randint(-4, 4), 255.0, random.uniform(1.0, 1.6), random.uniform(0.0, 6.28)])
        else:
            if hasattr(self, 'sleeping_zzzs') and self.sleeping_zzzs:
                self.sleeping_zzzs.clear()
                
        if hasattr(self, 'sleeping_zzzs') and self.sleeping_zzzs:
            for z in self.sleeping_zzzs:
                z[1] -= z[3] # Float upward
                z[4] += 0.08 # Sway phase
                z[0] += math.sin(z[4]) * 0.45 + 0.35 # Drift upward and to the right
                z[2] -= 3.5 # Fade out
            self.sleeping_zzzs = [z for z in self.sleeping_zzzs if z[2] > 0]

        # Floating Musical Notes for VIBING / music playback
        is_music = (anim_name == "VIBING" or getattr(self, 'is_listening_to_music', False))
        if is_music and anim_name != "SLEEPING":
            if self.tick_count % 16 == 0:
                note_symbols = [("..###", "..#.#", "..#.#", "###..", "###.."),
                                (".####", ".#..#", ".#..#", "##.##", "##.##")]
                sym = random.choice(note_symbols)
                side = random.choice([-1, 1])
                ox = side * random.randint(10, 17)
                oy = random.randint(-16, -8)
                drift_speed = random.uniform(0.8, 1.4)
                note_color = random.choice([
                    QColor(255, 110, 150),  # Pastel coral pink
                    QColor(100, 210, 255),  # Cyan
                    QColor(255, 220, 100),  # Sunny gold
                    QColor(180, 140, 255)   # Lavender
                ])
                self.music_notes.append([ox, oy, 255.0, drift_speed, sym, note_color, random.uniform(0.0, 6.28)])
        else:
            if hasattr(self, 'music_notes') and self.music_notes and not is_music:
                self.music_notes.clear()

        if hasattr(self, 'music_notes') and self.music_notes:
            for n in self.music_notes:
                n[1] -= n[3]  # float upward
                n[6] += 0.10  # sway phase
                n[0] += math.sin(n[6]) * 0.4  # gentle sway
                n[2] -= 4.0   # fade out
            self.music_notes = [n for n in self.music_notes if n[2] > 0]

        delta = self.mapFromGlobal(QCursor.pos()) - self.rect().center()
        size = max(2, int(self.scale_factor))
        self.cat.advance(self, anim_name, delta.x() / size, delta.y() / size + 6)

    def advance_motion(self, anim_name):
        # Natural blinking logic (NEVER while typing, dragged, sleeping, purring, or stretching!)
        if getattr(self, 'state', '') == "WAKING":
            self.is_blinking = True
        elif getattr(self, 'is_typing', False) or anim_name in ["TYPING", "DRAGGED", "SLEEPING", "PURRING", "STRETCHING"]:
            self.is_blinking = False
            self.blink_timer = random.randint(300, 500)
        else:
            if self.is_blinking:
                self.blink_duration -= 1
                if self.blink_duration <= 0:
                    self.is_blinking = False
                    self.blink_timer = random.randint(180, 420)
            else:
                self.blink_timer -= 1
                if self.blink_timer <= 0:
                    self.is_blinking = True
                    self.blink_duration = 3

        if self.keystroke_times:
            self.update_typing_speed(time.monotonic())
        if self.current_wpm < 55.0:
            self.is_angry = False

        # Heat natural cooling: if not typing > 60 WPM, decay heat to 0
        if hasattr(self, 'typing_heat') and self.typing_heat > 0:
            if not getattr(self, 'is_angry', False):
                self.typing_heat = max(0.0, self.typing_heat - 0.015)

        # FLUID MOCHI DRAG PHYSICS
        if getattr(self, 'is_dragging', False):
            # 1. Smooth scruff lift
            self.lift_offset += (24.0 - self.lift_offset) * 0.22
            
            # 2. Pendulum Tilt: opposes horizontal movement with fluid inertia
            target_tilt = max(-24.0, min(24.0, -self.drag_vx * 1.5))
            tilt_force = (target_tilt - self.wobble_angle) * 0.22
            self.wobble_vel = (self.wobble_vel + tilt_force) * 0.82
            self.wobble_angle += self.wobble_vel
            
            # 3. Fluid Mochi Stretch: stretches midsection based on vertical pull & drag speed
            drag_speed = math.hypot(self.drag_vx, self.drag_vy)
            target_stretch_rows = min(26.0, max(0.0, self.drag_vy * 0.85 + drag_speed * 0.40))
            self.current_stretch_rows += (target_stretch_rows - self.current_stretch_rows) * 0.25
            
            # Velocity decay
            self.drag_vx *= 0.86
            self.drag_vy *= 0.86
        else:
            # Dropped: fluid landing settle
            self.lift_offset += (0.0 - self.lift_offset) * 0.25
            self.wobble_angle *= 0.78
            if abs(self.wobble_angle) < 0.05:
                self.wobble_angle = 0.0
            self.wobble_vel = 0.0
            self.current_stretch_rows += (0.0 - self.current_stretch_rows) * 0.30

        # Cushioned Landing on Drop: decay frame counter
        if getattr(self, 'landing_cushion_frames', 0) > 0:
            self.landing_cushion_frames -= 1

        # Gentle Wake-Up Transition: decay waking frames and open eyes
        if getattr(self, 'state', '') == "WAKING":
            self.waking_frames = getattr(self, 'waking_frames', 0) - 1
            if self.waking_frames <= 0:
                self.state = "IDLE"
                self.is_blinking = False
                self.blink_timer = random.randint(180, 360)
            else:
                self.is_blinking = True

        if anim_name == "STRETCHING" and self.tick_count - self.stretch_start >= (90 if self.uses_sheet() else 180):
            self.state = "IDLE"
        if self.typing_timer > 0:
            self.typing_timer -= 1
            if self.typing_timer == 0:
                self.is_typing = False
                
    # --- Drawing ---
    @staticmethod
    def load_atlas(character="nyx"):
        directory = os.path.join(RESOURCE_DIR, "sprites")
        try:
            with open(os.path.join(directory, character + ".json"), encoding="utf8") as file:
                data = json.load(file)
            encoded = (Path(directory) / (character + ".png")).read_bytes()
            image = decode_sheet(encoded)
            if image.isNull() or not isinstance(data, dict):
                return None
            w, h = data["frameWidth"], data["frameHeight"]
            if (w, h) != (80, 80) or data["anchor"] != [40, 76]:
                return None
            tiles = []
            eye_size = (34, 9) if character == "billy" else (7, 7)
            for gaze_png in data["gaze"]:
                tile = QPixmap()
                if (not tile.loadFromData(base64.b64decode(gaze_png), "PNG")
                        or (tile.width(), tile.height()) != eye_size):
                    return None
                tiles.append(tile)
            if len(tiles) != 18:
                return None
            data["gaze"] = tiles
            required = {name: 24
                        for name in (*SHEET_GRIDS, *gestures(character), *FaceTouch.ROWS, "DREAM", "PERCH")}
            required.update(SETTLE=24, LAND=12, KEYS_OUT=8)
            for name, count in required.items():
                anim = data["animations"][name]
                eyes = anim["eyes"]
                if (not isinstance(eyes, list) or len(eyes) != count or any(
                        v is not None and (type(v) is not int or not 0 <= v <= 73)
                        for v in eyes)):
                    return None
                times = anim["durationsMs"]
                heads = anim["head"]
                if (not isinstance(heads, list) or len(heads) != count
                        or any(not isinstance(pt, list) or len(pt) != 2
                               or any(type(v) is not int or not 0 <= v < 80 for v in pt)
                               for pt in heads)):
                    return None
                row = anim["row"]
                if (not isinstance(row, int) or row < 0 or (row + 1) * h > image.height()
                        or not isinstance(times, list) or len(times) != count or count * w > image.width()
                        or any(type(t) is not int or t <= 0 for t in times)):
                    return None
            return encoded, data
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def uses_sheet(self):
        return self.settings.get("render_mode") == "sheet" and self.atlas is not None

    def reset_behavior(self):
        self.touch = None
        self.nose_press = False
        self.behavior = None
        if self.uses_sheet():
            data = self.atlas[1]
            character = next(key for key, atlas in self.atlases.items() if atlas is self.atlas)
            self.behavior = Behavior(character, data["animations"])
            self.touch = FaceTouch(character, data["animations"])

    @property
    def sheet_action(self):
        return (self.touch.action or self.behavior.action) if self.behavior else None

    def face_position(self, pos):
        # Invert draw_sheet's anchor transform, including half pixels at 150%.
        ps = max(2, int(self.scale_factor))
        row, frame = self.sheet_pose("IDLE")
        hx, hy = self.atlas[1]["animations"][row]["head"][frame]
        return ((pos.x()-self.width()//2)*2/ps + 40-hx,
                (pos.y()-self.height()//2)*2/ps + 44-hy)

    def can_touch(self):
        return (self.touch is not None and self.settings["sprite_petting"]
                and not self.suppressed and not self.landing_cushion_frames
                and not self.play.roll and self.state == "IDLE"
                and self.get_current_animation_name() == "IDLE")

    def update_sheet_action(self, name, cursor):
        # Share the presentation cursor sample and skip head lookup while far away.
        if (self.suppressed or self.play.roll or self.landing_cushion_frames
                or self.mouse_press_pos is not None or name != "IDLE" or self.state != "IDLE"):
            if self.touch.action or self.touch.zone:
                self.touch.reset()
            self.behavior.interrupt()
            return
        ps = max(2, int(self.scale_factor))
        delta = cursor - QPoint(self.width() // 2 - 5 * ps, self.height() // 2 - 4 * ps)
        distance = math.hypot(delta.x(), delta.y()) / ps
        if self.settings["sprite_petting"] and (distance < 32 or self.touch.action or self.touch.zone):
            x, y = self.face_position(cursor)
            self.touch.advance(self.tick_count, x, y, cursor.x()*2/ps)
            if self.touch.action:
                self.idle_time = 0
                self.behavior.petted(self.tick_count)
                return
        if self.pomo_active and self.pomo_mode == "focus":
            self.behavior.interrupt()
            return
        self.behavior.advance(self.tick_count, distance, self.idle_time, self.SLEEP_THRESHOLD)

    @staticmethod
    def gaze_direction(dx, dy):
        distance = math.hypot(dx, dy)
        if distance <= 12:
            return 4
        # Same angular sectors as the matrix renderer, quantized to one pixel.
        step_x = int(math.copysign(1, dx)) if abs(dx) > distance * .35 else 0
        step_y = int(math.copysign(1, dy)) if abs(dy) > distance * .35 else 0
        return 4 + step_x + 3 * step_y

    def sheet_frame(self, name, frame, direction, hands=None):
        if self.atlas[1]["animations"][name]["eyes"][frame] is None:
            direction = 4
        key = name, frame, direction, hands
        if key not in self.sheet_cache:
            encoded, data = self.atlas
            atlas = decode_sheet(encoded)
            anim = data["animations"][name]
            w, h = data["frameWidth"], data["frameHeight"]
            pixmap = atlas.copy(frame * w, anim["row"] * h, w, h)
            if hands is not None:
                # The keyboard and both forelegs share a fixed shoulder seam.
                # Replace transparent pixels too when the keyboard slides away.
                row, index = hands
                source = data["animations"][row]["row"]
                brush = QPainter(pixmap)
                brush.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
                left, width = (5, 57) if data["image"] == "billy.png" else (6, 50)
                brush.drawPixmap(left, 47, atlas, index*w + left, source*h + 47, width, 29)
                brush.end()
            top = anim["eyes"][frame]
            if top is not None and direction != 4:
                # Composite before scaling to keep the pupils on the fur's pixel grid.
                hx, hy = anim["head"][frame]
                tile = data["gaze"][direction + (9 if name == "WATCHING" else 0)]
                brush = QPainter(pixmap)
                # Nyx has separate eyes. Other sheets move a paired mask.
                for offset in ((-9, 3) if tile.width() == 7 else (-tile.width() // 2,)):
                    brush.drawPixmap(hx + offset, hy + top, tile)
                brush.end()
            if len(self.sheet_cache) >= 32:
                self.sheet_cache.pop(next(iter(self.sheet_cache)))
            self.sheet_cache[key] = pixmap
        return self.sheet_cache[key]

    def hand_pose(self, name):
        if not name.startswith("TYPING") or self.strike_tick is None:
            return None
        if self.typing_timer <= 8:
            return "KEYS_OUT", 8 - max(1, self.typing_timer)
        # Reverse part of the recovery on the first key, then tap in place.
        age = self.tick_count - self.strike_tick
        if self.lift_paws and age < 2:
            return "KEYS_OUT", 5 - 3*age
        hold = 3 if self.lift_paws else 1
        return "TYPING", (6 * self.sprite_paw + min(3, max(0, age - hold)))

    def sheet_pose(self, name):
        _, data = self.atlas
        if name == "IDLE" and self.sheet_action and self.state == "IDLE":
            name = self.sheet_action
        if name == "TYPING" and getattr(self, "is_listening_to_music", False):
            name = "TYPING_MUSIC"
        if name != self.sprite_state:
            music = ("VIBING", "TYPING_MUSIC")
            keep_beat = name in music and self.sprite_state in music
            self.sprite_state = name
            if not keep_beat:
                self.sprite_start = self.tick_count
        if self.touch.action and name == self.touch.action:
            return name, self.touch.frame
        if self.sleep_progress is not None and self.state in ("SLEEPING", "WAKING"):
            self.sprite_start = self.tick_count
            return "SETTLE", min(23, self.sleep_progress // 2)
        if self.landing_cushion_frames and name == "IDLE":
            self.sprite_start = self.tick_count
            return "LAND", 12 - self.landing_cushion_frames
        elapsed = (self.tick_count - self.sprite_start) * 20
        if self.perched and name == "IDLE" and self.state == "IDLE" and not self.seat_motion:
            name = "PERCH"
        if name == "SLEEPING" and not (self.pomo_active and self.pomo_mode == "focus"):
            name, elapsed = self.behavior.sleep_pose(elapsed)
        anim = data["animations"][name]
        times = anim["durationsMs"]
        elapsed = elapsed % sum(times) if anim["loop"] else min(elapsed, sum(times) - 1)
        frame = 0
        while elapsed >= times[frame]:
            elapsed -= times[frame]
            frame += 1
        return name, frame

    def eye_center(self, name, frame, x, y, ps):
        data = self.atlas[1]
        anim = data["animations"][name]
        top = anim["eyes"][frame]
        if top is None:
            return None
        head_x, head_y = anim["head"][frame]
        return QPoint(x + head_x * ps // 2,
                      y + (head_y + top + data["gaze"][0].height() // 2) * ps // 2)

    def draw_sheet(self, painter, name, cx, floor_y, ps):
        _, data = self.atlas
        name, frame = self.sheet_pose(name)
        anim = data["animations"][name]
        w, h = data["frameWidth"], data["frameHeight"]
        ax, ay = data["anchor"]
        # Two atlas pixels per original desktop grid unit.
        x, y = cx - ax * ps // 2, floor_y - ay * ps // 2
        if name == "DRAGGED":
            y -= int(self.lift_offset)
        elif name == "LAND":
            y -= round(self.lift_offset * max(0, 1 - frame / 3))
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        head_x, head_y = anim["head"][frame]
        eyes = self.eye_center(name, frame, x, y, ps)
        direction = 4
        if eyes is not None:
            center = painter.transform().map(eyes)
            delta = self.mapFromGlobal(QCursor.pos()) - center
            direction = self.gaze_direction(delta.x(), delta.y())
        rolling = self.play.roll and self.can_play()
        if rolling and eyes is not None:
            direction = 7
        painter.drawPixmap(QRect(x, y, w * ps // 2, h * ps // 2),
                           self.sheet_frame(name, frame, direction, self.hand_pose(name)))
        if rolling:
            self.play.draw_sheet_roll(painter, x + head_x * ps // 2, floor_y, ps,
                                      data["image"].split(".")[0])
        # Existing hats are centered 13 grid units from the matrix origin.
        return x + (head_x - 26) * ps // 2, y + head_y * ps // 2

    def paintEvent(self, event):
        self.paint_serial += 1
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        cx = self.width() // 2
        cy = self.height() // 2
        
        anim_name = self.get_current_animation_name()
        sheet = self.uses_sheet()
        pixel_size = max(2, int(self.scale_factor))
        floor_y = cy + 16 * pixel_size
        grid_w, grid_h = SHEET_GRIDS.get(anim_name, (32, 33)) if sheet else (32, 32)
        if sheet and anim_name == "DRAGGED":
            grid_h += int(self.current_stretch_rows)
        dest_width = grid_w * pixel_size
        dest_height = grid_h * pixel_size
        dest_x = cx - dest_width // 2
        dest_y = floor_y - dest_height - int(self.lift_offset)
        heat = self.typing_heat
        is_angry = self.is_angry
        # 1. Ground Shadow (anchored on desktop floor)
        shadow_w = int(dest_width * (0.50 if anim_name == "DRAGGED" else 0.70))
        shadow_h = max(5, int(dest_height * 0.10))
        shadow_x = cx - shadow_w // 2
        shadow_y = floor_y - (shadow_h // 2) + 2
        
        grad = QRadialGradient(shadow_x + shadow_w / 2, shadow_y + shadow_h / 2, shadow_w / 2)
        grad.setColorAt(0.0, QColor(15, 20, 30, 70 if anim_name != "DRAGGED" else 30))
        grad.setColorAt(0.5, QColor(15, 20, 30, 30 if anim_name != "DRAGGED" else 12))
        grad.setColorAt(1.0, QColor(15, 20, 30, 0))
        painter.setBrush(grad)
        painter.setPen(Qt.PenStyle.NoPen)
        if self.perched:
            painter.fillRect(shadow_x, floor_y-2, shadow_w, 2, QColor(15, 20, 30, 48))
        else:
            painter.drawEllipse(shadow_x, shadow_y, shadow_w, shadow_h)

        # 2. Scruff Pivot Physics & Transforms
        painter.save()

        # Pendulum wobble when dragged
        wobble = getattr(self, 'wobble_angle', 0.0)
        if sheet and anim_name == "DRAGGED" and abs(wobble) > 0.05:
            pivot_x = dest_x + dest_width / 2.0
            pivot_y = dest_y + 4.0 * pixel_size # Scruff grab point between ears
            painter.translate(pivot_x, pivot_y)
            painter.rotate(wobble)
            painter.translate(-pivot_x, -pivot_y)

        painter.setPen(Qt.PenStyle.NoPen)
        if sheet:
            dest_x, dest_y = self.draw_sheet(painter, anim_name, cx, floor_y, pixel_size)
        else:
            dest_x, dest_y = self.cat.draw(painter, self, anim_name, cx, floor_y, pixel_size)
        # Suppress accessories while typing, listening to music, or stretching
        is_typing_active = (anim_name in ["TYPING", "TYPING_MUSIC"] or getattr(self, 'is_typing', False))
        is_music_active = (anim_name in ["VIBING", "TYPING_MUSIC"] or getattr(self, 'is_listening_to_music', False))
        is_stretching_active = (anim_name == "STRETCHING")
        
        acc_key = self.settings.get("accessory", "none")
        if is_typing_active or is_music_active or is_stretching_active:
            acc_key = "none"

        if acc_key in ACCESSORIES and acc_key != "none":
            acc_data = ACCESSORIES[acc_key]
            acc_sprite = acc_data.get("sprite", [])
            acc_colors = acc_data.get("colors", {})
            # Align the brim to the moving forehead, independent of hat size.
            brim = 4 if sheet else 5
            cell = pixel_size * .75 if sheet else pixel_size
            center = dest_x + 13 * pixel_size
            baseline = dest_y + brim * pixel_size
            # Round shared edges once so fractional sizes leave no gaps.
            width = len(acc_sprite[0])
            xs = [center + round((i - width / 2) * cell) for i in range(width + 1)]
            ys = [baseline - round(i * cell) for i in range(len(acc_sprite), -1, -1)]
            
            painter.setPen(Qt.PenStyle.NoPen)
            for sy, sline in enumerate(acc_sprite):
                for sx, sch in enumerate(sline):
                    if sch in acc_colors:
                        painter.fillRect(xs[sx], ys[sy], xs[sx+1] - xs[sx],
                                         ys[sy+1] - ys[sy], acc_colors[sch])

        # Rising heat steam vapors when cat is angry or hot from typing (matching Image 5 reference)
        if (is_angry or heat > 0.40) and anim_name == "TYPING":
            steam_offsets = [-7, 0, 7]
            head_cx = dest_x + (18 if sheet else 13) * pixel_size
            head_top_y = dest_y + int(1 * pixel_size)
            painter.setPen(Qt.PenStyle.NoPen)
            for i, sx in enumerate(steam_offsets):
                phase = (self.tick_count * 3 + i * 11) % 40
                drift_x = head_cx + int((sx + math.sin(phase * 0.3) * 1.5) * pixel_size)
                drift_y = head_top_y - int(phase * pixel_size * 0.5)
                alpha = max(0, min(250, int(255 * (1.0 - phase / 40.0))))
                steam_color = QColor(235, 40, 40, alpha)
                painter.setBrush(steam_color)
                dash_w = max(2, int(pixel_size * 0.9))
                dash_h = max(3, int(pixel_size * 2.2))
                painter.drawRect(drift_x, drift_y, dash_w, dash_h)


        # Floating Sleeping Zzzs
        if not sheet and anim_name == "SLEEPING" and hasattr(self, 'sleeping_zzzs') and self.sleeping_zzzs:
            font = QFont("Segoe UI", 12, QFont.Weight.Bold)
            font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
            painter.setFont(font)
            head_x = dest_x + int(18 * pixel_size)
            head_y = dest_y + int(4 * pixel_size)
            for z in self.sleeping_zzzs:
                alpha = int(max(0, min(255, z[2])))
                painter.setPen(QColor(120, 190, 255, alpha))
                zx = int(head_x + z[0] * pixel_size * 0.4)
                zy = int(head_y + z[1] * pixel_size * 0.4)
                painter.drawText(zx, zy, "z" if alpha < 120 else "Z")

        # Floating Musical Notes for VIBING & music playback
        is_music = (anim_name == "VIBING" or getattr(self, 'is_listening_to_music', False))
        if not sheet and is_music and hasattr(self, 'music_notes') and self.music_notes and anim_name != "SLEEPING":
            dot = max(1, pixel_size // 2)
            head_x = dest_x + 13 * pixel_size
            head_y = dest_y - 2 * pixel_size
            for n in self.music_notes:
                alpha = int(max(0, min(255, n[2])))
                col = QColor(n[5])
                col.setAlpha(alpha)
                nx = int(head_x + n[0] * pixel_size * .9)
                ny = int(head_y + n[1] * pixel_size * 0.45)
                for r, line in enumerate(n[4]):
                    for c, pixel in enumerate(line):
                        if pixel == "#":
                            painter.fillRect(nx + c*dot, ny + r*dot, dot, dot, col)

        # Restore coordinate space for speech bubble and HUD
        painter.restore()

        # 6. Speech Bubble / Reminders / Pomodoro / Now Playing
        self.bubble_interactive_rect = QRect()
        msg_to_draw = None
        if self.pending:
            msg_to_draw = self.pending[0]
            if len(self.pending) > 1:
                msg_to_draw += f"\n{len(self.pending)-1} more · Click for next"
        elif hasattr(self, 'track_bubble_message') and self.track_bubble_message:
            msg_to_draw = self.track_bubble_message
        elif hasattr(self, 'pinned_message') and self.pinned_message:
            msg_to_draw = self.pinned_message
        elif hasattr(self, 'pomo_active') and self.pomo_active:
            mins = self.pomo_seconds // 60
            secs = self.pomo_seconds % 60
            if getattr(self, 'pomo_mode', 'focus') == "break":
                msg_to_draw = f"☕ Break {mins:02d}:{secs:02d}"
            else:
                task = getattr(self, 'current_task', '').strip()
                if task:
                    if len(task) > 24:
                        task = task[:21] + "..."
                    msg_to_draw = f"🍅 {task}\n{mins:02d}:{secs:02d}"
                else:
                    msg_to_draw = f"🍅 {mins:02d}:{secs:02d}"

        if msg_to_draw:
            font = QFont("Segoe UI", 10, QFont.Weight.Bold)
            font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
            painter.setFont(font)
            fm = painter.fontMetrics()
            
            lines = msg_to_draw.split('\n')
            max_w = max(fm.horizontalAdvance(l) for l in lines)
            pad_x = 16
            pad_y = 10
            bubble_w = max(max_w + (pad_x * 2), 70)
            bubble_h = len(lines) * fm.height() + (pad_y * 2)
            
            base_bubble_y = dest_y - 6
            bx = cx - (bubble_w / 2)
            by = base_bubble_y - bubble_h - 10
            self.bubble_interactive_rect = QRect(int(bx - 6), int(by - 6), int(bubble_w + 12), int(bubble_h + 16))
            
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setBrush(QColor(255, 255, 255, 245))
            painter.setPen(QColor(180, 185, 200, 180))
            painter.drawRoundedRect(int(bx), int(by), int(bubble_w), int(bubble_h), 12, 12)
            
            # Pointer tail pointing down to cat head
            pointer = QPolygonF([
                QPointF(cx - 7, by + bubble_h),
                QPointF(cx + 7, by + bubble_h),
                QPointF(cx, by + bubble_h + 9)
            ])
            painter.setBrush(QColor(255, 255, 255, 245))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(pointer)
            
            painter.setPen(QColor(180, 185, 200, 180))
            painter.drawLine(QPointF(cx - 7, by + bubble_h), QPointF(cx, by + bubble_h + 9))
            painter.drawLine(QPointF(cx + 7, by + bubble_h), QPointF(cx, by + bubble_h + 9))
            
            # Text rendering
            painter.setPen(QColor(30, 35, 45))
            y_start = int(by + pad_y + fm.ascent())
            for l in lines:
                text_x = int(bx + (bubble_w - fm.horizontalAdvance(l)) / 2)
                painter.drawText(text_x, y_start, l)
                y_start += fm.height()

        # 7. Floating Love Hearts (during purring or petting)
        if not sheet and (anim_name == "PURRING" or getattr(self, 'is_petting', False)) and hasattr(self, 'hearts') and self.hearts:
            heart_matrix = [
                ".XX.XX.",
                "XXXXXXX",
                "XXXXXXX",
                ".XXXXX.",
                "..XXX..",
                "...X..."
            ]
            painter.setPen(Qt.PenStyle.NoPen)
            ps = 2
            for h in self.hearts:
                alpha = int(max(0, min(255, h[2])))
                hx = int(cx + h[0])
                hy = int(dest_y + h[1] + 10)
                
                fill_color = QColor(255, 75, 115, alpha)
                highlight_color = QColor(255, 185, 205, alpha)
                
                for r_idx, row in enumerate(heart_matrix):
                    for c_idx, ch in enumerate(row):
                        if ch == 'X':
                            px = hx + (c_idx - 3) * ps
                            py = hy + (r_idx - 3) * ps
                            if r_idx == 1 and c_idx in (1, 4):
                                painter.setBrush(highlight_color)
                            else:
                                painter.setBrush(fill_color)
                            painter.drawRect(px, py, ps, ps)



    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_active = False
            # 1. Click-to-Dismiss Speech Bubbles ("Now Playing" or sticky reminders)
            if hasattr(self, 'bubble_interactive_rect') and not self.bubble_interactive_rect.isNull():
                if self.bubble_interactive_rect.contains(event.pos()):
                    if self.pending:
                        self.pending.pop(0)
                        self.save_and_apply_settings()
                        self.update()
                        return
                    if self.track_bubble_message:
                        self.track_bubble_message = None
                    elif self.pinned_message:
                        self.clear_pinned_message()
                    if hasattr(self, '_track_bubble_timer') and self._track_bubble_timer:
                        self._track_bubble_timer.stop()
                    self.bubble_interactive_rect = QRect()
                    self.update()
                    return  # Dismiss immediately without waiting for timeout, consume click

            if self.state == "SLEEPING":
                self.wake_up()

            self.nose_press = self.can_touch() and self.touch.hit(*self.face_position(event.pos())) == "BOOP"
            self._press_active = True
            self.mouse_press_pos = event.globalPosition().toPoint()
            self.last_drag_pos = event.globalPosition().toPoint()
            self.drag_has_started = False
            self.drag_vx = 0.0
            self.drag_vy = 0.0
            self.wobble_angle = 0.0
            self.wobble_vel = 0.0

    def mouseMoveEvent(self, event):
        if getattr(self, 'mouse_press_pos', None):
            curr_pos = event.globalPosition().toPoint()
            if not getattr(self, 'drag_has_started', False):
                dist = math.hypot(curr_pos.x() - self.mouse_press_pos.x(), curr_pos.y() - self.mouse_press_pos.y())
                if dist >= 4:
                    self.drag_has_started = True
                    self.leave_edge()
                    self.is_dragging = True
                    self.is_petting = False
                    if hasattr(self, '_purr_timer') and self._purr_timer:
                        self._purr_timer.stop()
                    self.state = "DRAGGED"
                    self.setCursor(Qt.CursorShape.SizeAllCursor)
            
            if getattr(self, 'is_dragging', False):
                dx = curr_pos.x() - self.last_drag_pos.x()
                dy = curr_pos.y() - self.last_drag_pos.y()
                self.last_drag_pos = curr_pos
                self.move(self.x() + dx, self.y() + dy)
                # Fluid velocity tracking
                self.drag_vx = self.drag_vx * 0.65 + dx * 0.35
                self.drag_vy = self.drag_vy * 0.65 + dy * 0.35
                self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not getattr(self, '_press_active', False):
                return
            self._press_active = False
            was_dragging = getattr(self, 'drag_has_started', False)
            self.is_dragging = False
            self.drag_has_started = False
            self.mouse_press_pos = None
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            if was_dragging:
                point = self.pos() + self.pet_center()
                if event.modifiers() & Qt.KeyboardModifier.ShiftModifier or not self.drop_at_edge(point):
                    self.settle_position(point)
                    self.landing_cushion_frames = 12 if self.uses_sheet() else 6
                self.state = "IDLE"
                self.idle_time = 0
            elif self.nose_press and self.can_touch():
                self.idle_time = 0
                self.behavior.petted(self.tick_count)
                self.touch.start("BOOP", self.tick_count)
            elif self.state != "WAKING":
                self.start_purring()
            self.nose_press = False
            self.update()

    def start_purring(self):
        if self.uses_sheet():
            self.behavior.petted(self.tick_count)
        self.state = "PURRING"
        self.is_petting = True
        self.idle_time = 0
        if not self.uses_sheet():
            self.hearts.append([random.randint(-8, 8), random.randint(-28, -16), 255.0, random.uniform(0.8, 1.4)])
        self._purr_timer.start(3000)

    def reset_to_idle(self):
        self.is_petting = False
        if self.state == "PURRING":
            self.state = "IDLE"
        self.update()

def smoke_test(application):
    """Exercise the packaged Qt event loop without hooks or a real profile."""
    import tempfile
    global SETTINGS_FILE
    with tempfile.TemporaryDirectory() as folder:
        SETTINGS_FILE = str(Path(folder) / "settings.json")
        pet = PetWidget(monitor_input=False)
        pet.visibility_timer.stop()
        application.aboutToQuit.connect(pet.cleanup)
        pet.show()
        pet.settings_window.show()

        def verify():
            window = pet.settings_window
            if (not pet.tick_count or not pet.paint_serial or pet.tray_icon.icon().isNull()
                    or window.grab().isNull() or not all(pet.atlases.values())):
                application.exit(2)
                return
            for key, button in window.character_buttons.items():
                button.click()
                if pet.atlas is not pet.atlases[key] or pet.grab().isNull():
                    application.exit(3)
                    return
            window.generator_button.click()
            if (pet.uses_sheet() or pet.grab().isNull() or pet.store.error
                    or load_settings()["render_mode"] != "particles"):
                application.exit(4)
                return
            application.quit()

        QTimer.singleShot(500, verify)
        return application.exec()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    if sys.argv[1:] == ["--smoke-test"]:
        sys.exit(smoke_test(app))

    import traceback
    def excepthook(exc_type, exc_value, exc_tb):
        try:
            with (PROFILE.parent / "error.log").open("w", encoding="utf-8") as f:
                traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
        except OSError:
            sys.__excepthook__(exc_type, exc_value, exc_tb)
    sys.excepthook = excepthook

    # Keep a single writer across versions, even if the executable is renamed.
    try:
        PROFILE.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass  # The store reports the error and allows a retry.
    profile_lock = QLockFile(str(PROFILE.with_suffix(".lock")))
    profile_lock.setStaleLockTime(0)
    if not profile_lock.tryLock() and profile_lock.error() == QLockFile.LockError.LockFailedError:
        QMessageBox.information(None, "Nyx is already running",
                                "Use the tray icon to open Settings or quit the other copy before upgrading.")
        sys.exit(0)
    pet = PetWidget()
    if pet.store.error:
        pet.settings_window.open_settings()
    app.aboutToQuit.connect(pet.cleanup)
    pet.check_fullscreen()
    if not pet.suppressed:
        pet.show()
    sys.exit(app.exec())

