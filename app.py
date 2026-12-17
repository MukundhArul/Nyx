import sys
import base64
import time
import os
import json
import math
import random
from datetime import datetime
import ctypes
from ctypes import wintypes
# pyrefly: ignore [missing-import]
from PyQt6.QtWidgets import (QApplication, QWidget, QMenu, QInputDialog, QSystemTrayIcon,
                             QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QCheckBox, 
                             QLineEdit, QPushButton, QDateTimeEdit, QSpinBox, QGroupBox,
                             QTabWidget, QRadioButton)
# pyrefly: ignore [missing-import]
from PyQt6.QtGui import (QPainter, QCursor, QColor, QAction, QFont, QPixmap,
                         QIcon, QPolygonF, QPen, QRadialGradient)
# pyrefly: ignore [missing-import]
from PyQt6.QtCore import Qt, QPoint, QPointF, QRect, QTimer, pyqtSignal, QThread, QDateTime
from pynput import mouse, keyboard
# pyrefly: ignore [missing-import]
import pygetwindow as gw

APP_DIR = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = getattr(sys, '_MEIPASS', APP_DIR)
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")
SPRITE_CHARACTERS = {"nyx": "Nyx", "toothless": "Toothless", "knight": "Hollow Knight"}
KNIGHT_MOVES = ("SHADE_DASH", "CRYSTAL_HEART", "WRAITHS")
DEFAULT_SETTINGS = {
    "render_mode": "sheet",
    "sprite_character": "nyx",
    "scale_factor": 3.0,
    "react_to_typing": True,
    "stretch_interval_min": 30,
    "water_interval_min": 60,
    "pomodoro_enabled": False,
    "pomo_focus_min": 25,
    "pomo_break_min": 5,
    "reminders": [],
    "always_on_top": True,
    "matrix_r": 24,
    "matrix_g": 24,
    "matrix_b": 27,
    "matrix_outline_r": 20,
    "matrix_outline_g": 20,
    "matrix_outline_b": 20,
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
        "offsets": {},
    },
    "crown": {
        "name": "Golden Crown",
        "icon": "👑",
        "desc": "Grand royal gold crown with sparkling jewel insets",
        "sprite": [
            ".W.....W.....W.",
            "WGW...WGW...WGW",
            "WGGW.WGGGW.WGGW",
            "WGGGWWGGGWGGGGW",
            "WGgGGggGGggGGgW",
            "WGRBgRGBggGRBgW",
            "WGGGGGGGGGGGGGW",
            ".WGGGGGGGGGGGW.",
            "..WWWWWWWWWWW..",
        ],
        "colors": {
            'W': QColor(255, 255, 255),
            'G': QColor(255, 215, 0),
            'g': QColor(220, 145, 0),
            'R': QColor(255, 30, 70),
            'B': QColor(0, 220, 255),
            '#': QColor(50, 35, 0),
        },
        "offsets": {
            "IDLE": (6, -5),
            "DRAGGED": (6, -5),
            "SLEEPING": (6, -5),
        }
    },
    "wizard": {
        "name": "Wizard Hat",
        "icon": "🧙",
        "desc": "Grand mystical purple hat with glowing golden star band",
        "sprite": [
            "........YYY......",
            "........YYY......",
            ".........W.......",
            "........WPPW.....",
            ".......WPpPW.....",
            ".......WPPPW.....",
            "......WPpPPW.....",
            "......WPPPPW.....",
            ".....WPPpPPPW....",
            "....WPPPPPPPW....",
            "...WYYYYYYYYYW...",
            "...WYgBggBgGYW...",
            "..WPPPPPPPPPPPW..",
            ".WWWWWWWWWWWWWWW.",
            ".###############.",
        ],
        "colors": {
            'W': QColor(255, 255, 255),
            'P': QColor(138, 65, 225),
            'p': QColor(78, 30, 140),
            'Y': QColor(255, 215, 0),
            'g': QColor(215, 140, 0),
            'B': QColor(0, 230, 255),
            '#': QColor(25, 12, 45),
        },
        "offsets": {
            "IDLE": (5, -10),
            "DRAGGED": (5, -10),
            "SLEEPING": (5, -10),
        }
    },
    "party": {
        "name": "Party Hat",
        "icon": "🎉",
        "desc": "Joyful festive party cone hat with confetti stripes & pom-pom",
        "sprite": [
            "....WW....",
            "...WYYW...",
            "....##....",
            "...#CC#...",
            "..#CCCC#..",
            "..#YYYY#..",
            ".#YYYYYY#.",
            ".#MMMMMM#.",
            "#MMMMMMMM#",
            "#WWWWWWWW#",
        ],
        "colors": {
            'W': QColor(255, 255, 255),
            'Y': QColor(255, 215, 0),
            'C': QColor(0, 215, 235),
            'M': QColor(245, 55, 140),
            '#': QColor(40, 25, 50),
        },
        "offsets": {
            "IDLE": (8, -7),
            "DRAGGED": (8, -7),
            "SLEEPING": (8, -7),
        }
    }
}

COAT_PRESETS = {
    "black": {
        "name": "Black",
        "icon": "🌑",
        "r": 24, "g": 24, "b": 27,
        "outline_r": 20, "outline_g": 20, "outline_b": 20,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#18181B",
        "desc": "Classic sleek obsidian midnight shade"
    },
    "slate": {
        "name": "Slate",
        "icon": "🌪️",
        "r": 72, "g": 78, "b": 92,
        "outline_r": 40, "outline_g": 44, "outline_b": 54,
        "nose_r": 255, "nose_g": 150, "nose_b": 170,
        "hex": "#484E5C",
        "desc": "Cool smoky graphite slate shade"
    },
    "navy": {
        "name": "Navy",
        "icon": "🌊",
        "r": 34, "g": 56, "b": 96,
        "outline_r": 18, "outline_g": 30, "outline_b": 54,
        "nose_r": 255, "nose_g": 145, "nose_b": 175,
        "hex": "#223860",
        "desc": "Deep oceanic midnight starlight blue"
    },
    "espresso": {
        "name": "Espresso",
        "icon": "☕",
        "r": 84, "g": 52, "b": 38,
        "outline_r": 48, "outline_g": 28, "outline_b": 20,
        "nose_r": 255, "nose_g": 155, "nose_b": 160,
        "hex": "#543426",
        "desc": "Rich roasted coffee mocha brown"
    },
    "tuxedo": {
        "name": "Tuxedo",
        "icon": "🎩",
        "r": 24, "g": 24, "b": 27,
        "outline_r": 20, "outline_g": 20, "outline_b": 20,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#24242A",
        "desc": "Dapper black cat with crisp white chest ascot"
    },
    "ginger": {
        "name": "Ginger",
        "icon": "🧡",
        "r": 230, "g": 120, "b": 38,
        "outline_r": 150, "outline_g": 60, "outline_b": 15,
        "nose_r": 255, "nose_g": 145, "nose_b": 160,
        "hex": "#E67826",
        "desc": "Warm marmalade tabby with sweet cinnamon stripes"
    },
    "calico": {
        "name": "Calico",
        "icon": "🎨",
        "r": 218, "g": 222, "b": 228,
        "outline_r": 180, "outline_g": 185, "outline_b": 195,
        "nose_r": 255, "nose_g": 140, "nose_b": 165,
        "hex": "#DADEE4",
        "desc": "Soft light grey with abstract ginger and obsidian blotches"
    }
}

MATRIX_COLORS = {
    'P': QColor(26, 26, 26),     # Comnyang official dark body (#1A1A1A, overridden by settings)
    'W': QColor(255, 255, 255),  # Pure white eyes, whiskers, markings
    'B': QColor(10, 10, 10),     # Dark pupil / mouth
    'K': QColor(153, 151, 151),  # Official keycap top (#999797)
    'k': QColor(96, 94, 94),     # Official keycap side bevel (#605E5E)
    'D': QColor(34, 34, 34),     # Official keycap bottom bevel (#222222)
    'S': QColor(20, 20, 20),     # Outline / shading
    'N': QColor(255, 140, 165),  # Pink nose & inner ears
    'M': QColor(255, 75, 95),    # Coral red headphones
}

def is_eye_pupil(anim_name, r, c):
    """Accurately identifies pupil pixels (char 'P' inside eye white ring) across all animations."""
    if anim_name in ["IDLE", "VIBING", "WATCHING"]:
        return (9 <= r <= 11) and ((7 <= c <= 9) or (18 <= c <= 20))
    elif anim_name in ["TYPING", "TYPING_MUSIC"]:
        return (12 <= r <= 14) and ((12 <= c <= 14) or (21 <= c <= 23))
    elif anim_name == "DRAGGED":
        return (9 <= r <= 11) and ((7 <= c <= 8) or (19 <= c <= 20))
    elif anim_name == "STRETCHING":
        return (15 <= r <= 17) and ((9 <= c <= 11) or (20 <= c <= 22))
    elif anim_name == "PURRING":
        return (9 <= r <= 10) and ((7 <= c <= 9) or (18 <= c <= 20))
    return False

def is_eye_protected_zone(anim_name, r, c):
    """Zone around eyes and face that should NEVER be overlaid by stripes or patches."""
    if anim_name in ["IDLE", "VIBING", "WATCHING", "PURRING"]:
        return (8 <= r <= 15) and (5 <= c <= 23)
    elif anim_name in ["TYPING", "TYPING_MUSIC"]:
        return (11 <= r <= 15) and (10 <= c <= 26)
    elif anim_name == "DRAGGED":
        return (8 <= r <= 13) and (5 <= c <= 23)
    elif anim_name == "STRETCHING":
        return (14 <= r <= 18) and (7 <= c <= 25)
    return False

def is_typing_keycap_bevel(frame_idx, r, c):
    """Dark 3D keycap shadow pixels encoded as 'P' in TYPING/TYPING_MUSIC frames."""
    if frame_idx == 0:
        if (r == 34 and c == 18) or (35 <= r <= 40 and 15 <= c <= 18):
            return True
        if 37 <= r <= 40 and 35 <= c <= 38:
            return True
    else:
        if (27 <= r <= 29 and 18 <= c <= 19) or (30 <= r <= 35 and 17 <= c <= 19) or (36 <= r <= 40 and 15 <= c <= 18):
            return True
        if 37 <= r <= 40 and 35 <= c <= 38:
            return True
    return False

MATRIX_FRAMES = {
'IDLE': [
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW.....WWW",
            "....WWPPPPPPPPPPPPPPPWW.....WPPW",
            "....WPPPPPPPPPPPPPPPPPWW....WPPW",
            "...WWPPPPPPPPPPPPPPPPPPW....WPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW...WWW..",
            "....WWPPPPPPPPPPPPPPPWW...WPPPW.",
            "....WPPPPPPPPPPPPPPPPPWW..WPPPW.",
            "...WWPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
    ],
    'TYPING': [
        [
            "..............P..........P....................",
            ".............PP.........PPP...................",
            "............PPPP........PPPP..................",
            "............PPPPP......PPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPPP.................",
            "..........PPPPPPPPPPPPPPPPPPPP................",
            "..........PPPPPPPPPPPPPPPPPPPP...........PP...",
            ".........PPPPPPPPPPPPPPPPPPPPPP.........PPPP..",
            ".........PPPWWWPPPPPPWWWPPPPPPPPP.......PPPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPP......PPPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPPP......PPPP.",
            ".....PPPPPPWPPPWPPPPWPPPWPPPPPPPPPPP....PPPPP.",
            "..........PPWWWPPPPPPWWWPPPPPPPPPPPPP.PPPPPPP.",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP..",
            "......PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP...",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP.....",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPP........",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPP.PPPPPPPPPPPKKKKKKKP.......",
            "............PPPPPPP..PPPKPPPPPPKKKKKKKK.......",
            "............PPPPPPP..PPKKPPPPPPKKKKKKKKP......",
            "...........PPPPPPPP..PPKPPPPPPPKKKKKKKKP......",
            ".....KKKKKKPPPPPPPP..PKKPPPPPPPKKKKKKKPP......",
            "....KKKKKKKPPPPPPPk..PKKPPPPPPkKKKKKKKPP......",
            "...KKKKKKKKPPPPPPPKP.KKKKPPPPPKKKKKKKKPP......",
            "...KKKKKKKPPPPPPPPKP.KKKKKKKKKKKKKKKKPPP......",
            "..KKKKKKKKPPPPPPPPPPWKKKKKKKKKKKKKKKWPPP......",
            "..KKKKKKKKPPPPPPPKP.KWKKKKKKKKKKKKKWPPP.......",
            ".KKKKKKKKKPPPPPPKKP.kKWWWWWWWWWWWWWKPPP.......",
            ".KKKKKKKKKKKKKKKKPP.kkkkkkkkkkkkkkkkPPP.......",
            "WKKKKKKKKKKKKKKKWP..kkkkkkkkkkkkkkkkPP........",
            "KWKKKKKKKKKKKKKWPP..kkkkkkkkkkkkkkkkPP........",
            "kKWWWWWWWWWWWWWKP...kkkkkkkkkkkkkkkkP.........",
            ".kkkkkkkkkkkkkkPP....kkkkkkkkkkkkkkPP.........",
            "..kkkkkkkkkkkkkP......kkkkkkkkkkkkkP..........",
        ],
        [
            "..............P..........P....................",
            ".............PP.........PPP...................",
            "............PPPP........PPPP..................",
            "............PPPPP......PPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPP..................",
            "...........PPPPPPPPPPPPPPPPPP.................",
            "..........PPPPPPPPPPPPPPPPPPPP................",
            "..........PPPPPPPPPPPPPPPPPPPP................",
            ".........PPPPPPPPPPPPPPPPPPPPPP...............",
            ".........PPPWWWPPPPPPWWWPPPPPPPPP.........PP..",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPP.......PPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPPP......PPPPP",
            "......PPPPPWPPPWPPPPWPPPWPPPPPPPPPPP.....PPPPP",
            "..........PPWWWPPPPPPWWWPPPPPPPPPPPPP.....PPPP",
            ".......PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP....PPPPP",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.PPPPPPP",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP.",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP..",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP....",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "...........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "...........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            ".....KKKKKKPPPPPPPP.PPPPPPPPPPPPPPPPPPP.......",
            "....KKKKKKKPPPPPPPK..PPPPPPPPPPPPPPPPPP.......",
            "...KKKKKKKPPPPPPPPKP.PPPPPPPPPPPPPPPPPP.......",
            "...KKKKKKKPPPPPPPPKP.PPPPPPPPPPPPPPPPPP.......",
            "..KKKKKKKKPPPPPPPKPP.PPPPPPPPPPKKKKKKKP.......",
            "..KKKKKKKKPPPPPPKKPP.PPPPPPPPPPKKKKKKKK.......",
            ".KKKKKKKKKKKKKKKKKPP.PPKPPPPPPKKKKKKKKKP......",
            ".KKKKKKKKKKKKKKKKPPP.PPKPPPPPPKKKKKKKKKP......",
            "WKKKKKKKKKKKKKKKWPPP.PKKPPPPPPKKKKKKKKPP......",
            "KWKKKKKKKKKKKKKWPPP..PKPPPPPPPKKKKKKKKP.......",
            "kKWWWWWWWWWWWWWKPPP..KKPPPPPPPKKKKKKKKP.......",
            "kkkkkkkkkkkkkkkkPPP..KKPPPPPPkKKKKKKKPP.......",
            "kkkkkkkkkkkkkkkkPP..WKKKPPPPPKKKKKKKWP........",
            "kkkkkkkkkkkkkkkkPP..KWKKKKKKKKKKKKKWPP........",
            "kkkkkkkkkkkkkkkkP...kKWWWWWWWWWWWWWKP.........",
            ".kkkkkkkkkkkkkkPP....kkkkkkkkkkkkkkPP.........",
            "..kkkkkkkkkkkkkP......kkkkkkkkkkkkkP..........",
        ],
    ],
    'TYPING_MUSIC': [
        [
            "..............P..........P....................",
            ".............PP.........PPP...................",
            "............PPPPWWWWWWWWWPPP..................",
            "............PPPWMMMMMMMMMWPP..................",
            "........WWWWPPWMPPPPPPPPPMWWWWW...............",
            ".......WMMMMWMPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            "........WWWWPPPPPPPPPPPPPPPWWWW..........PP...",
            ".........PPPPPPPPPPPPPPPPPPPPPP.........PPPP..",
            ".........PPPWWWPPPPPPWWWPPPPPPPPP.......PPPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPP......PPPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPPP......PPPP.",
            ".....PPPPPPWPPPWPPPPWPPPWPPPPPPPPPPP....PPPPP.",
            "..........PPWWWPPPPPPWWWPPPPPPPPPPPPP.PPPPPPP.",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP..",
            "......PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP...",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP.....",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPP........",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "............PPPPPPP.PPPPPPPPPPPKKKKKKKP.......",
            "............PPPPPPP..PPPKPPPPPPKKKKKKKK.......",
            "............PPPPPPP..PPKKPPPPPPKKKKKKKKP......",
            "...........PPPPPPPP..PPKPPPPPPPKKKKKKKKP......",
            ".....KKKKKKPPPPPPPP..PKKPPPPPPPKKKKKKKPP......",
            "....KKKKKKKPPPPPPPk..PKKPPPPPPkKKKKKKKPP......",
            "...KKKKKKKKPPPPPPPKP.KKKKPPPPPKKKKKKKKPP......",
            "...KKKKKKKPPPPPPPPKP.KKKKKKKKKKKKKKKKPPP......",
            "..KKKKKKKKPPPPPPPPPPWKKKKKKKKKKKKKKKWPPP......",
            "..KKKKKKKKPPPPPPPKP.KWKKKKKKKKKKKKKWPPP.......",
            ".KKKKKKKKKPPPPPPKKP.kKWWWWWWWWWWWWWKPPP.......",
            ".KKKKKKKKKKKKKKKKPP.kkkkkkkkkkkkkkkkPPP.......",
            "WKKKKKKKKKKKKKKKWP..kkkkkkkkkkkkkkkkPP........",
            "KWKKKKKKKKKKKKKWPP..kkkkkkkkkkkkkkkkPP........",
            "kKWWWWWWWWWWWWWKP...kkkkkkkkkkkkkkkkP.........",
            ".kkkkkkkkkkkkkkPP....kkkkkkkkkkkkkkPP.........",
            "..kkkkkkkkkkkkkP......kkkkkkkkkkkkkP..........",
        ],
        [
            "..............P..........P....................",
            ".............PP.........PPP...................",
            "............PPPPWWWWWWWWWPPP..................",
            "............PPPWMMMMMMMMMWPP..................",
            "........WWWWPPWMPPPPPPPPPMWWWWW...............",
            ".......WMMMMWMPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            ".......WMMMMWPPPPPPPPPPPPPWMMMMW..............",
            "........WWWWPPPPPPPPPPPPPPPWWWW...............",
            ".........PPPPPPPPPPPPPPPPPPPPPP...............",
            ".........PPPWWWPPPPPPWWWPPPPPPPPP.........PP..",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPP.......PPPP.",
            ".........PPWPPPWPPPPWPPPWPPPPPPPPPP......PPPPP",
            "......PPPPPWPPPWPPPPWPPPWPPPPPPPPPPP.....PPPPP",
            "..........PPWWWPPPPPPWWWPPPPPPPPPPPPP.....PPPP",
            ".......PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP....PPPPP",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.PPPPPPP",
            "..........PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP.",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP..",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP....",
            "............PPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "...........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            "...........PPPPPPPPPPPPPPPPPPPPPPPPPPPP.......",
            ".....KKKKKKPPPPPPPP.PPPPPPPPPPPPPPPPPPP.......",
            "....KKKKKKKPPPPPPPK..PPPPPPPPPPPPPPPPPP.......",
            "...KKKKKKKPPPPPPPPKP.PPPPPPPPPPPPPPPPPP.......",
            "...KKKKKKKPPPPPPPPKP.PPPPPPPPPPPPPPPPPP.......",
            "..KKKKKKKKPPPPPPPKPP.PPPPPPPPPPKKKKKKKP.......",
            "..KKKKKKKKPPPPPPKKPP.PPPPPPPPPPKKKKKKKK.......",
            ".KKKKKKKKKKKKKKKKKPP.PPKPPPPPPKKKKKKKKKP......",
            ".KKKKKKKKKKKKKKKKPPP.PPKPPPPPPKKKKKKKKKP......",
            "WKKKKKKKKKKKKKKKWPPP.PKKPPPPPPKKKKKKKKPP......",
            "KWKKKKKKKKKKKKKWPPP..PKPPPPPPPKKKKKKKKP.......",
            "kKWWWWWWWWWWWWWKPPP..KKPPPPPPPKKKKKKKKP.......",
            "kkkkkkkkkkkkkkkkPPP..KKPPPPPPkKKKKKKKPP.......",
            "kkkkkkkkkkkkkkkkPP..WKKKPPPPPKKKKKKKWP........",
            "kkkkkkkkkkkkkkkkPP..KWKKKKKKKKKKKKKWPP........",
            "kkkkkkkkkkkkkkkkP...kKWWWWWWWWWWWWWKP.........",
            ".kkkkkkkkkkkkkkPP....kkkkkkkkkkkkkkPP.........",
            "..kkkkkkkkkkkkkP......kkkkkkkkkkkkkP..........",
        ],
    ],
'PURRING': [
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPWWPPPPPPWPWWPPPW........",
            "...WPWWPPWPPPPPPWPPWWPPWW.......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPWWPPPPPPWPWWPPPW........",
            "...WPWWPPWPPPPPPWPPWWPPWW.......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW.....WWW",
            "....WWPPPPPPPPPPPPPPPWW.....WPPW",
            "....WPPPPPPPPPPPPPPPPPWW....WPPW",
            "...WWPPPPPPPPPPPPPPPPPPW....WPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPWWPPPPPPWPWWPPPW........",
            "...WPWWPPWPPPPPPWPPWWPPWW.......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW...WWW..",
            "....WWPPPPPPPPPPPPPPPWW...WPPPW.",
            "....WPPPPPPPPPPPPPPPPPWW..WPPPW.",
            "...WWPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
    ],
    'SLEEPING': [
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPPPPPPPPPPPPPPPPPW........",
            "...WPPWWWWPPPPPPPWWWWPPW........",
            "...WPPPPPPPPPPPPPPPPPPPPW.......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPPPPPPPPPPPPPPPPPW........",
            "...WPPWWWWPPPPPPPWWWWPPW........",
            "...WPPPPPPPPPPPPPPPPPPPPW.......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW.....WWW",
            "....WWPPPPPPPPPPPPPPPWW.....WPPW",
            "....WPPPPPPPPPPPPPPPPPWW....WPPW",
            "...WWPPPPPPPPPPPPPPPPPPW....WPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
    ],
'DRAGGED': [
        [
            ".......WWW........WWW...........",
            "......WWPWW......WWPWW..........",
            ".....WWPPWW......WWPPWW.........",
            ".....WPPPPWWWWWWWWPPPPW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWWWWPPPPPPPPWWWWPPW.......",
            "WWWWPPWPPWPPPPPPPPWPPWPPWWWW....",
            "WPPPWPPWPPWPPPPPPWPPWPPWPPPW....",
            "WWWWPPWPPWPPWWWWPPWPPWPPWWWW....",
            "...WPPWWWW.WWBBWW.WWWWPPW.......",
            "...WWPPPPP.WBBBBW.PPPPPWW.......",
            "WWWWPPPPPP.WWWWWW.PPPPPPWWWW....",
            "WPPPWPPPPPPPPPPPPPPPPPPWPPPW....",
            "WWWWPPPPPPPPPPPPPPPPPPPPWWWW....",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            ".....WWPPPPPPPPPPPPPPWW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WWPWPPPPPPPPPPPPPPWPWW.......",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            "......WPPPPPPPPPPPPPPW..........",
            "......WPPPPPPPPPPPPPPW...WWW....",
            ".....WPPPPPPPPPPPPPPPPW.WPPPW...",
            "....WPPPPPPPPPPPPPPPPPPWWPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WPPPPPPPPPPPPPPPPPPPPPW.....",
            ".....WPPPPPPPPPPPPPPPPPPPW......",
            ".....WPPPPPPWWWWPPPPPPW.........",
            ".....WPPPPPW....WPPPPPW.........",
            ".....WPPPPPW.....WWWWW..........",
            ".....WPPPPPW....................",
            "......WWWWW.....................",
        ],
        [
            ".......WWW........WWW...........",
            "......WWPWW......WWPWW..........",
            ".....WWPPWW......WWPPWW.........",
            ".....WPPPPWWWWWWWWPPPPW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWWWWPPPPPPPPWWWWPPW.......",
            "WWWWPPWPPWPPPPPPPPWPPWPPWWWW....",
            "WPPPWPPWPPWPPPPPPWPPWPPWPPPW....",
            "WWWWPPWPPWPPWWWWPPWPPWPPWWWW....",
            "...WPPWWWW.WWBBWW.WWWWPPW.......",
            "...WWPPPPP.WBBBBW.PPPPPWW.......",
            "WWWWPPPPPP.WWWWWW.PPPPPPWWWW....",
            "WPPPWPPPPPPPPPPPPPPPPPPWPPPW....",
            "WWWWPPPPPPPPPPPPPPPPPPPPWWWW....",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            ".....WWPPPPPPPPPPPPPPWW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WWPWPPPPPPPPPPPPPPWPWW.......",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            "......WPPPPPPPPPPPPPPW..........",
            "......WPPPPPPPPPPPPPPW....WWW...",
            ".....WPPPPPPPPPPPPPPPPW..WPPPW..",
            "....WPPPPPPPPPPPPPPPPPPW.WPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPWWPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            ".....WPPPPPPPPPPPPPPPPPPPW......",
            ".....WPPPPPPWWWWPPPPPPW.........",
            ".....WPPPPPW....WPPPPPW.........",
            ".....WPPPPPW....WPPPPPW.........",
            "......WWWWW......WWWWW..........",
            "................................",
        ],
        [
            ".......WWW........WWW...........",
            "......WWPWW......WWPWW..........",
            ".....WWPPWW......WWPPWW.........",
            ".....WPPPPWWWWWWWWPPPPW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWWWWPPPPPPPPWWWWPPW.......",
            "WWWWPPWPPWPPPPPPPPWPPWPPWWWW....",
            "WPPPWPPWPPWPPPPPPWPPWPPWPPPW....",
            "WWWWPPWPPWPPWWWWPPWPPWPPWWWW....",
            "...WPPWWWW.WWBBWW.WWWWPPW.......",
            "...WWPPPPP.WBBBBW.PPPPPWW.......",
            "WWWWPPPPPP.WWWWWW.PPPPPPWWWW....",
            "WPPPWPPPPPPPPPPPPPPPPPPWPPPW....",
            "WWWWPPPPPPPPPPPPPPPPPPPPWWWW....",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            ".....WWPPPPPPPPPPPPPPWW.........",
            "....WWPPPPPPPPPPPPPPPPWW........",
            "...WWPPPPPPPPPPPPPPPPPPWW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WPPWPPPPPPPPPPPPPPWPPW.......",
            "...WWPWPPPPPPPPPPPPPPWPWW.......",
            "....WWPPPPPPPPPPPPPPPPWW........",
            ".....WPPPPPPPPPPPPPPPPW.........",
            "......WPPPPPPPPPPPPPPW..........",
            "......WPPPPPPPPPPPPPPW.....WWW..",
            ".....WPPPPPPPPPPPPPPPPW...WPPPW.",
            "....WPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "....WPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            ".....WPPPPPPPPPPPPPPPPPPPW......",
            ".....WPPPPPPWWWWPPPPPPW.........",
            ".....WPPPPPW....WPPPPPW.........",
            "......WWWWW.....WPPPPPW.........",
            "................WPPPPPW.........",
            ".................WWWWW..........",
        ],
    ],
'VIBING': [
        [
            ".......WWW.......WWW............",
            "......WWPWWWWWWWWWPWW...........",
            ".....WWPPWMMMMMMMMWPWW..........",
            ".....WPPWMWWWWWWWPMWPW..........",
            "..WWWWMWMPPPPPPPPPPMWMWWWW......",
            ".WMMMWPPPPPPPPPPPPPPPWWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            "..WWWWPWWWPPPPPPPWWWPPWWWW......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPWWWWWWWWWPWW...........",
            ".....WWPPWMMMMMMMMWPWW..........",
            ".....WPPWMWWWWWWWPMWPW..........",
            "..WWWWMWMPPPPPPPPPPMWMWWWW......",
            ".WMMMWPPPPPPPPPPPPPPPWWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            "..WWWWPWWWPPPPPPPWWWPPWWWW......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW.....WWW",
            "....WWPPPPPPPPPPPPPPPWW.....WPPW",
            "....WPPPPPPPPPPPPPPPPPWW....WPPW",
            "...WWPPPPPPPPPPPPPPPPPPW....WPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPWWWWWWWWWPWW...........",
            ".....WWPPWMMMMMMMMWPWW..........",
            ".....WPPWMWWWWWWWPMWPW..........",
            "..WWWWMWMPPPPPPPPPPMWMWWWW......",
            ".WMMMWPPPPPPPPPPPPPPPWWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            "..WWWWPWWWPPPPPPPWWWPPWWWW......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW...WWW..",
            "....WWPPPPPPPPPPPPPPPWW...WPPPW.",
            "....WPPPPPPPPPPPPPPPPPWW..WPPPW.",
            "...WWPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPWWWWWWWWWPWW...........",
            ".....WWPPWMMMMMMMMWPWW..........",
            ".....WPPWMWWWWWWWPMWPW..........",
            "..WWWWMWMPPPPPPPPPPMWMWWWW......",
            ".WMMMWPPPPPPPPPPPPPPPWWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            ".WMMMWPPPPPPPPPPPPPPPPWMMMW.....",
            "..WWWWPWWWPPPPPPPWWWPPWWWW......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
    ],
'WATCHING': [
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPWW.....WWPWW...........",
            ".....WWPPWW.....WWPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW.....WWW",
            "....WWPPPPPPPPPPPPPPPWW.....WPPW",
            "....WPPPPPPPPPPPPPPPPPWW....WPPW",
            "...WWPPPPPPPPPPPPPPPPPPW....WPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW...WWW..",
            "....WWPPPPPPPPPPPPPPPWW...WPPPW.",
            "....WPPPPPPPPPPPPPPPPPWW..WPPPW.",
            "...WWPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
        [
            ".......WWW.......WWW............",
            "......WWPW......WWPWW...........",
            ".....WWPPWW.....WPPPWW..........",
            ".....WPPPPWWWWWWWPPPPW..........",
            "....WWPPPPPPPPPPPPPPPW..........",
            "....WPPPPPPPPPPPPPPPPWW.........",
            "....WPPPPPPPPPPPPPPPPPWW........",
            "....WPPPPPPPPPPPPPPPPPPW........",
            "...WWPPWWWPPPPPPPWWWPPPW........",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "...WPPWPPPWPPPPPPWPPPWPPW.......",
            "WWWWPPWPPPWPPPPPPWPPPWPPWWWW....",
            "...WPPPWWWPPPPPPPPWWWPPPPW......",
            "WWWWPPPPPPPPPPPPPPPPPPPPPWWWW...",
            "...WPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW......",
            "....WPPPPPPPPPPPPPPPPPWW....WWW.",
            "....WWPPPPPPPPPPPPPPPWW....WPPPW",
            "....WPPPPPPPPPPPPPPPPPWW...WPPPW",
            "...WWPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW...WPPPW",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPW..WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPW.WPPPW.",
            "...WPPPPPPPPPPPPPPPPPPPPWWPPPW..",
            "...WWPPPPPPPPPPPPPPPPPPPPPPPPW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WPPPPPPPPPPPPPPPPPPPPPPW....",
            "....WWWWPPPPPPPPPPPPWWWWWWWW....",
            ".....WWWPPPPWWWWPPPPWWWW........",
            ".......WPPPPW..WPPPPW...........",
            ".......WWWWWW..WWWWWW...........",
        ],
    ],
    'STRETCHING': [
        [
            ".......................................................",
            ".........WWW........WWW................................",
            "........WWPWW......WWPWW...............................",
            ".......WWPPWWW....WWPPPWW.......................WWWW...",
            ".......WPPPPWW....WWPPPPW........WWWWWWW.......WWPPWW..",
            "......WWPPPPPWWWWWWPPPPPW......WWWPPPPPWWW.....WPPPPWW.",
            "......WPPPPPPPPPPPPPPPPPW....WWWPPPPPPPPPWWW...WPPPPPW.",
            "......WPPPPPPPPPPPPPPPPPW...WWPPPPPPPPPPPPPW...WPPPPPW.",
            "......WPPPPPPPPPPPPPPPPPWWWWWPPPPPPPPPPPPPPWW..WWPPPPW.",
            ".....WWPPPPPPPPPPPPPPPPPPWWPPPPPPPPPPPPPPPPPWWWWPPPPPW.",
            ".....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWWPPPPPPPW.",
            "....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW.",
            "....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWWW...",
            "....WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPPWWWW.....",
            "WWWWWWPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "WWWWWWPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW........",
            ".....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW........",
            ".....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            "......WWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            ".........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            ".........WPPPPPPPWWPPPPPPPWWWWPPPPPPWWPPPPPPPW.........",
            ".........WPPPPPPPWWPPPPPPPWPWWPPPPPPWWPPPPPPPW.........",
            "........WWPPPPPPPWWPPPPPPPPWWPPPPPPPWWPPPPPPPW.........",
            "........WPPPPPPPPPPPPPPPPPPWPPPPPPPPWWPPPPPPPW.........",
            "........WPPPPPPPPPPPPPPPPWWWWPPPPPPWWPPPPPPPWW.........",
            "........WPPPPPPPWWPPPPPPPWW.WPPPPPPW.WPPPPPPW..........",
            ".......WWPPPPPPPWWPPPPPPWW..WPPPPPPW.WPPPPPPW..........",
            ".......WPPPPPPPPPPPPPPPPW...WPPPPPPW.WPPPPPPW..........",
            ".......WPPPPPPPWWPPPPPPPW...WWPPPPWW.WWPPPPWW..........",
            ".......WPPPPPPPWWPPPPPPPW....WWWWWW...WWWWWW...........",
            ".......WWPPPPPWWWWPPPPPWW..............................",
            "........WWWWWWW..WWWWWWW...............................",
        ],
        [
            "................................................WWWW...",
            "...............................................WWPPWW..",
            "...............................................WPPPPWW.",
            "............WWW........WWW.....................WPPPPPW.",
            "...........WWPWW......WWPWW.........WWWWWWW....WPPPPPW.",
            "..........WWPPWWW....WWPPPPW......WWWPPPPPPWW..WWPPPPWW",
            "..........WPPPPWW....WWPPPPW....WWWPPPPPPPPPWWWWPPPPPWW",
            ".........WWPPPPPWWWWWWPPPPPW...WWPPPPPPPPPPPPPPPPPPPPWW",
            ".........WPPPPPPPPPPPPPPPPPW.WWWPPPPPPPPPPPPPPPPPPPPPWW",
            ".........WPPPPPPPPPPPPPPPPPWWWPPPPPPPPPPPPPPPPPPPPPPWW.",
            ".........WPPPPPPPPPPPPPPPPPWPPPPPPPPPPPPPPPPPPPPPPWWW..",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW....",
            "........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW.....",
            ".......WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWWWWPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWWWWPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "......WWPPPPPPPPPPPPPPPPPPWWWWWWWWWWPPPPPPWPPPPPW......",
            ".....WWPPPPPPPPPPPPPPPPPPWW.......WWPPPPPWWPPPPPW......",
            "....WWPPPPPPPPPPPPPPPPPPWW........WPPPPPPWWPPPPWW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW........WPPPPPPWWPPPPW.......",
            "..WWPPPPPPPPPPPPPPPPPPPWW.........WPPPPPPWWPPPPW.......",
            "..WPPPPPPPPPPPPPPPPPPPPW..........WPPPPPPWWPPPPW.......",
            "..WPPPPPPPPPPPPPPPPPPPW...........WWPPPPPWWWPPPWW......",
            "..WWPPPPPPPPPPPPPPPPPWW............WWWWWWW.WWWWWW......",
            "...WWPPPPPPWWPPPPPPWWW.................................",
            "....WWPPPPWWWWPPPPWW...................................",
            ".....WWWWWW..WWWWWW....................................",
            ".......................................................",
        ],
        [
            "...............................................WWWW....",
            "..............................................WWPPWW...",
            "..............................................WPPPPWWW.",
            "..............................................WPPPPPWW.",
            "..............................................WPPPPPPW.",
            "..............................................WWPPPPPW.",
            ".............WWWW........WWW.........WWWWWWWW.WWPPPPPW.",
            "............WWPPWW......WWPPWW......WWWPPPPPWWWPPPPPPW.",
            "...........WWPPPWW.....WWPPPWW....WWPPPPPPPPPPPPPPPPWW.",
            "...........WPPPPPWW...WWPPPPPW...WWPPPPPPPPPPPPPPPPWW..",
            "..........WWPPPPPPWWWWWPPPPPPW.WWWPPPPPPPPPPPPPPPPWW...",
            "..........WWPPPPPPPPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPWW....",
            "..........WWPPPPPPPPPPPPPPPPPWPPPPPPPPPPPPPPPPPPPWW....",
            "..........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "........WPPWWPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPWW...",
            "....WWWWWPPPPWWPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "........WPPPPPPWWPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WWWWWPPPPWWPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "........WPPWWPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPWW...",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".......WWWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".....WWWPPPPPPPPPPPPPPPPPPPPWWWWWWWWWWPPPPPPWPPPPPW....",
            "...WWWPPPPPPPPPPPPPPPPPPPPPWW.......WWPPPPPWWPPPPWW....",
            "..WWPPPPPPPPPPPPPPPPPPPPPPWW........WWPPPPPWWPPPPW.....",
            ".WWPPPPPPPPPPPPPPPPPPPPPWWW.........WPPPPPPWWPPPPW.....",
            ".WPPPPPPPPPPPPPPPPPPPPPWW...........WPPPPPPWWPPPPW.....",
            ".WPPPPPPPPPPPPPPPPPPPPWW............WWPPPPPWWWPPPWW....",
            ".WWPPPPPPPPPPPPPPPPPPWW..............WWWWWWW..WWWWW....",
            "..WWPPPPPPPWWPPPPPPWWW.................................",
            "...WWWWPPPWWWWPPPPWW...................................",
            "......WWWWW..WWWWWW....................................",
            ".......................................................",
        ],
        [
            "...............................................WWWW....",
            "..............................................WWPPWW...",
            "..............................................WPPPPWWW.",
            "..............................................WPPPPPWW.",
            "..............................................WPPPPPPW.",
            "..............................................WWPPPPPW.",
            ".............WWWW........WWW.........WWWWWWWW.WWPPPPPW.",
            "............WWPPWW......WWPPWW......WWWPPPPPWWWPPPPPPW.",
            "...........WWPPPWW.....WWPPPWW....WWPPPPPPPPPPPPPPPPWW.",
            "...........WPPPPPWW...WWPPPPPW...WWPPPPPPPPPPPPPPPPWW..",
            "..........WWPPPPPPWWWWWPPPPPPW.WWWPPPPPPPPPPPPPPPPWW...",
            "..........WWPPPPPPPPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPWW....",
            "..........WWPPPPPPPPPPPPPPPPPWPPPPPPPPPPPPPPPPPPPWW....",
            "..........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "........WPPWWPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPWW...",
            "....WWWWWPPPPWWPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "........WPPPPPPWWPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "....WWWWWPPPPWWPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW...",
            "........WPPWWPPPPPPPPPPWWPPPPPPPPPPPPPPPPPPPPPPPPPWW...",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            "..........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".......WWWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW....",
            ".....WWWPPPPPPPPPPPPPPPPPPPPWWWWWWWWWWPPPPPPWPPPPPW....",
            "...WWWPPPPPPPPPPPPPPPPPPPPPWW.......WWPPPPPWWPPPPWW....",
            "..WWPPPPPPPPPPPPPPPPPPPPPPWW........WWPPPPPWWPPPPW.....",
            ".WWPPPPPPPPPPPPPPPPPPPPPWWW.........WPPPPPPWWPPPPW.....",
            ".WPPPPPPPPPPPPPPPPPPPPPWW...........WPPPPPPWWPPPPW.....",
            ".WPPPPPPPPPPPPPPPPPPPPWW............WWPPPPPWWWPPPWW....",
            ".WWPPPPPPPPPPPPPPPPPPWW..............WWWWWWW..WWWWW....",
            "..WWPPPPPPPWWPPPPPPWWW.................................",
            "...WWWWPPPWWWWPPPPWW...................................",
            "......WWWWW..WWWWWW....................................",
            ".......................................................",
        ],
        [
            "................................................WWWW...",
            "...............................................WWPPWW..",
            "...............................................WPPPPWW.",
            "............WWW........WWW.....................WPPPPPW.",
            "...........WWPWW......WWPWW.........WWWWWWW....WPPPPPW.",
            "..........WWPPWWW....WWPPPPW......WWWPPPPPPWW..WWPPPPWW",
            "..........WPPPPWW....WWPPPPW....WWWPPPPPPPPPWWWWPPPPPWW",
            ".........WWPPPPPWWWWWWPPPPPW...WWPPPPPPPPPPPPPPPPPPPPWW",
            ".........WPPPPPPPPPPPPPPPPPW.WWWPPPPPPPPPPPPPPPPPPPPPWW",
            ".........WPPPPPPPPPPPPPPPPPWWWPPPPPPPPPPPPPPPPPPPPPPWW.",
            ".........WPPPPPPPPPPPPPPPPPWPPPPPPPPPPPPPPPPPPPPPPWWW..",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW....",
            "........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW.....",
            ".......WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWWWWPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            "...WWWWWPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            ".......WWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW......",
            "......WWPPPPPPPPPPPPPPPPPPWWWWWWWWWWPPPPPPWPPPPPW......",
            ".....WWPPPPPPPPPPPPPPPPPPWW.......WWPPPPPWWPPPPPW......",
            "....WWPPPPPPPPPPPPPPPPPPWW........WPPPPPPWWPPPPWW......",
            "...WWPPPPPPPPPPPPPPPPPPPWW........WPPPPPPWWPPPPW.......",
            "..WWPPPPPPPPPPPPPPPPPPPWW.........WPPPPPPWWPPPPW.......",
            "..WPPPPPPPPPPPPPPPPPPPPW..........WPPPPPPWWPPPPW.......",
            "..WPPPPPPPPPPPPPPPPPPPW...........WWPPPPPWWWPPPWW......",
            "..WWPPPPPPPPPPPPPPPPPWW............WWWWWWW.WWWWWW......",
            "...WWPPPPPPWWPPPPPPWWW.................................",
            "....WWPPPPWWWWPPPPWW...................................",
            ".....WWWWWW..WWWWWW....................................",
            ".......................................................",
        ],
        [
            ".......................................................",
            ".........WWW........WWW................................",
            "........WWPWW......WWPWW...............................",
            ".......WWPPWWW....WWPPPWW.......................WWWW...",
            ".......WPPPPWW....WWPPPPW........WWWWWWW.......WWPPWW..",
            "......WWPPPPPWWWWWWPPPPPW......WWWPPPPPWWW.....WPPPPWW.",
            "......WPPPPPPPPPPPPPPPPPW....WWWPPPPPPPPPWWW...WPPPPPW.",
            "......WPPPPPPPPPPPPPPPPPW...WWPPPPPPPPPPPPPW...WPPPPPW.",
            "......WPPPPPPPPPPPPPPPPPWWWWWPPPPPPPPPPPPPPWW..WWPPPPW.",
            ".....WWPPPPPPPPPPPPPPPPPPWWPPPPPPPPPPPPPPPPPWWWWPPPPPW.",
            ".....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWWPPPPPPPW.",
            "....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW.",
            "....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW..",
            "....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWWW...",
            "....WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPPWWWW.....",
            "WWWWWWPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WPPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "WWWWWWPPWPPPWPPPPPPWPPPWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WPPPPWWWWPPPPPPPWWWWPPPPPPPPPPPPPPPPPPPPPPW........",
            "....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW........",
            ".....WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPWW........",
            ".....WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            "......WWWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            "........WWPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            ".........WPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPW.........",
            ".........WPPPPPPPWWPPPPPPPWWWWPPPPPPWWPPPPPPPW.........",
            ".........WPPPPPPPWWPPPPPPPWPWWPPPPPPWWPPPPPPPW.........",
            "........WWPPPPPPPWWPPPPPPPPWWPPPPPPPWWPPPPPPPW.........",
            "........WPPPPPPPPPPPPPPPPPPWPPPPPPPPWWPPPPPPPW.........",
            "........WPPPPPPPPPPPPPPPPWWWWPPPPPPWWPPPPPPPWW.........",
            "........WPPPPPPPWWPPPPPPPWW.WPPPPPPW.WPPPPPPW..........",
            ".......WWPPPPPPPWWPPPPPPWW..WPPPPPPW.WPPPPPPW..........",
            ".......WPPPPPPPPPPPPPPPPW...WPPPPPPW.WPPPPPPW..........",
            ".......WPPPPPPPWWPPPPPPPW...WWPPPPWW.WWPPPPWW..........",
            ".......WPPPPPPPWWPPPPPPPW....WWWWWW...WWWWWW...........",
            ".......WWPPPPPWWWWPPPPPWW..............................",
            "........WWWWWWW..WWWWWWW...............................",
        ],
    ],
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                s = json.load(f)
                for k, v in DEFAULT_SETTINGS.items():
                    if k not in s:
                        s[k] = v
                return s
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)

class SettingsWindow(QWidget):
    def __init__(self, pet_widget):
        super().__init__()
        self.pet = pet_widget
        self.setWindowTitle("Nyx Settings")
        self.setFixedSize(410, 550)
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e24;
                color: #e0e0e0;
                font-family: Arial;
                font-size: 12px;
            }
            QTabWidget::pane {
                border: 1px solid #36364c;
                background-color: #1e1e28;
                border-radius: 6px;
                top: -1px;
            }
            QTabBar::tab {
                background-color: #2b2b36;
                color: #a0a0a0;
                padding: 8px 14px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
                font-size: 11px;
            }
            QTabBar::tab:selected {
                background-color: #5c6bc0;
                color: #ffffff;
            }
            QTabBar::tab:hover:!selected {
                background-color: #383848;
                color: #ffffff;
            }
            QRadioButton::indicator {
                width: 10px;
                height: 10px;
                border: 2px solid #84869b;
                border-radius: 7px;
                background: #1e1e24;
            }
            QRadioButton::indicator:checked {
                border-color: #b6deff;
                background: #528cfa;
            }
            QGroupBox {
                border: 1px solid #333;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px;
                color: #a0a0a0;
            }
            QLineEdit, QDateTimeEdit {
                background-color: #2b2b36;
                border: 1px solid #444;
                padding: 5px;
                border-radius: 4px;
            }
            QSpinBox {
                background-color: #2b2b36;
                border: 1px solid #444;
                padding: 2px;
                border-radius: 4px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                width: 20px;
            }
            QPushButton {
                background-color: #5c6bc0;
                border: none;
                padding: 5px 15px;
                border-radius: 4px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #7986cb;
            }
            QSlider::groove:horizontal {
                border: 1px solid #999999;
                height: 8px;
                background: #2b2b36;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #90caf9;
                border: 1px solid #5c6bc0;
                width: 14px;
                margin: -4px 0;
                border-radius: 7px;
            }
        """)

        # Root Layout with TabWidget
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(10, 10, 10, 10)
        
        self.tabs = QTabWidget()
        
        # ==========================================
        # TAB 1: 🎩 WARDROBE (Ribbons & Hats)
        # ==========================================
        tab_wardrobe = QWidget()
        wardrobe_layout = QVBoxLayout()
        wardrobe_layout.setContentsMargins(10, 12, 10, 10)
        wardrobe_layout.setSpacing(10)
        
        w_title = QLabel("Nyx's Wardrobe")
        w_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #ffffff;")
        wardrobe_layout.addWidget(w_title)
        
        w_desc = QLabel("Equip an adorable pixel accessory for Nyx to wear:")
        w_desc.setStyleSheet("color: #a0a5b5; font-size: 11px;")
        wardrobe_layout.addWidget(w_desc)
        
        self.acc_buttons = []
        acc_list = [
            ("none", "None", "❌", "Natural Nyx without accessories"),
            ("crown", "Golden Crown", "👑", "Grand royal gold crown with sparkling jewel insets"),
            ("wizard", "Wizard Hat", "🧙", "Grand mystical purple hat with glowing star band"),
            ("party", "Party Hat", "🎉", "Joyful festive party cone hat with confetti & pom-pom"),
        ]
        
        acc_cards_layout = QGridLayout()
        acc_cards_layout.setSpacing(8)
        
        for idx, (key, name, icon, desc) in enumerate(acc_list):
            btn = QPushButton(f"{icon}  {name}\n    {desc}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self.set_accessory(k))
            row = idx // 2
            col = idx % 2
            acc_cards_layout.addWidget(btn, row, col)
            self.acc_buttons.append((btn, key, icon, name))
            
        wardrobe_layout.addLayout(acc_cards_layout)
        
        self.wardrobe_status_label = QLabel()
        self.wardrobe_status_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #80cbc4; margin-top: 6px;")
        wardrobe_layout.addWidget(self.wardrobe_status_label)
        wardrobe_layout.addStretch()
        tab_wardrobe.setLayout(wardrobe_layout)
        self.update_wardrobe_buttons_ui()
        
        # ==========================================
        # TAB 2: 🎨 APPEARANCE (Size & Coat Color)
        # ==========================================
        tab_appearance = QWidget()
        app_layout = QVBoxLayout()
        app_layout.setContentsMargins(10, 12, 10, 10)
        app_layout.setSpacing(12)
        
        renderer = QGroupBox("Rendering mode")
        choices = QHBoxLayout(renderer)
        self.sheet_button = QRadioButton("Sprite Sheet")
        self.generator_button = QRadioButton("Particle Generator")
        choices.addWidget(self.sheet_button)
        choices.addWidget(self.generator_button)
        self.sheet_button.setEnabled(self.pet.atlas is not None)
        if self.pet.atlas is None:
            self.sheet_button.setToolTip("No valid sprite sheets found in the sprites folder.")
        self.sheet_button.setChecked(self.pet.uses_sheet())
        self.generator_button.setChecked(not self.pet.uses_sheet())
        app_layout.addWidget(renderer)

        # Cat Size (Small, Medium, Large)
        size_group = QGroupBox("Companion Size")
        size_layout = QVBoxLayout()
        size_btns_layout = QHBoxLayout()
        size_btns_layout.setSpacing(8)
        self.size_presets = [
            ("Small", 2.0),
            ("Medium", 3.0),
            ("Large", 4.0),
        ]
        self.size_buttons = []
        for name, factor in self.size_presets:
            btn = QPushButton(name)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, f=factor: self.set_size(f))
            size_btns_layout.addWidget(btn)
            self.size_buttons.append((btn, factor))
        size_layout.addLayout(size_btns_layout)
        
        self.size_status_label = QLabel()
        self.size_status_label.setStyleSheet("font-size: 11px; margin-top: 4px;")
        size_layout.addWidget(self.size_status_label)
        size_group.setLayout(size_layout)
        app_layout.addWidget(size_group)
        self.update_size_buttons_ui()
        
        # --- Predefined Cat Coats (Solid Dark Shades & Special Skins) ---
        color_group = QGroupBox("Cat Coats && Skins")
        color_layout = QVBoxLayout()
        color_layout.setSpacing(6)
        
        desc_label = QLabel("Choose a coat shade or special cat skin:")
        desc_label.setStyleSheet("color: #a0a5b5; font-size: 11px;")
        color_layout.addWidget(desc_label)
        self.characters = QWidget()
        buttons = QHBoxLayout(self.characters)
        buttons.setContentsMargins(0, 0, 0, 0)
        self.character_buttons = {}
        for key, title in SPRITE_CHARACTERS.items():
            button = QRadioButton(title)
            button.setEnabled(self.pet.atlases[key] is not None)
            button.setChecked(self.pet.atlas is not None and self.pet.atlas is self.pet.atlases[key])
            button.clicked.connect(lambda checked, name=key: self.set_character(name))
            buttons.addWidget(button)
            self.character_buttons[key] = button
        color_layout.addWidget(self.characters)
        self.pose_preview = QLabel()
        self.pose_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        color_layout.addWidget(self.pose_preview)
        
        swatches_layout = QGridLayout()
        swatches_layout.setSpacing(8)
        
        self.preset_buttons = []
        for idx, (key, info) in enumerate(COAT_PRESETS.items()):
            btn = QPushButton(f"{info['icon']} {info['name']}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self.set_coat_preset(k))
            row = idx // 4
            col = idx % 4
            swatches_layout.addWidget(btn, row, col)
            self.preset_buttons.append((btn, key, info["hex"]))
            
        color_layout.addLayout(swatches_layout)
        
        self.color_status_label = QLabel()
        self.color_status_label.setStyleSheet("font-size: 11px; margin-top: 4px;")
        color_layout.addWidget(self.color_status_label)
        self.update_preset_buttons_ui()
        
        color_group.setLayout(color_layout)
        self.coat_group = color_group
        self.coat_hint = desc_label
        self.update_render_controls()
        self.sheet_button.toggled.connect(self.set_render_mode)
        app_layout.addWidget(color_group)

        # Behavior & Reactions
        beh_group = QGroupBox("Behavior")
        beh_layout = QVBoxLayout()
        self.typing_cb = QCheckBox("React to typing (tap paws along with keystrokes)")
        self.typing_cb.setChecked(self.pet.settings.get("react_to_typing", True))
        self.typing_cb.stateChanged.connect(self.on_typing_changed)
        beh_layout.addWidget(self.typing_cb)
        beh_group.setLayout(beh_layout)
        app_layout.addWidget(beh_group)

        app_layout.addStretch()
        tab_appearance.setLayout(app_layout)
        
        # ==========================================
        # TAB 3: ⏱️ TIMERS & REMINDERS (General)
        # ==========================================
        tab_general = QWidget()
        gen_layout = QVBoxLayout()
        gen_layout.setContentsMargins(10, 12, 10, 10)
        gen_layout.setSpacing(10)
        
        # Intervals / Timers
        int_group = QGroupBox("Timers")
        int_layout = QVBoxLayout()
        
        s_row = QHBoxLayout()
        s_row.addWidget(QLabel("Stretch break (min, 0 = off)"))
        self.stretch_spin = QSpinBox()
        self.stretch_spin.setMaximum(999)
        self.stretch_spin.setValue(self.pet.settings["stretch_interval_min"])
        self.stretch_spin.valueChanged.connect(self.on_stretch_changed)
        s_row.addWidget(self.stretch_spin)
        
        test_stretch_btn = QPushButton("Stretch Nyx")
        test_stretch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        test_stretch_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a2d3d;
                color: #5c9aff;
                border: 1px solid #5c6bc0;
                border-radius: 5px;
                padding: 4px 8px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #33364a;
                border: 1px solid #7986cb;
            }
        """)
        test_stretch_btn.clicked.connect(self.pet.trigger_stretch)
        s_row.addWidget(test_stretch_btn)
        int_layout.addLayout(s_row)
        
        w_row = QHBoxLayout()
        w_row.addWidget(QLabel("Drink water (min, 0 = off)"))
        self.water_spin = QSpinBox()
        self.water_spin.setMaximum(999)
        self.water_spin.setValue(self.pet.settings["water_interval_min"])
        self.water_spin.valueChanged.connect(self.on_water_changed)
        w_row.addWidget(self.water_spin)
        int_layout.addLayout(w_row)
        
        self.pomo_cb = QCheckBox("Pomodoro enabled")
        self.pomo_cb.setChecked(self.pet.settings["pomodoro_enabled"])
        self.pomo_cb.stateChanged.connect(self.on_pomo_cb_changed)
        int_layout.addWidget(self.pomo_cb)
        
        pf_row = QHBoxLayout()
        pf_row.addWidget(QLabel("Focus (min)"))
        self.pomo_f_spin = QSpinBox()
        self.pomo_f_spin.setMaximum(999)
        self.pomo_f_spin.setValue(self.pet.settings["pomo_focus_min"])
        self.pomo_f_spin.valueChanged.connect(self.on_pomo_f_changed)
        pf_row.addWidget(self.pomo_f_spin)
        int_layout.addLayout(pf_row)
        
        pb_row = QHBoxLayout()
        pb_row.addWidget(QLabel("Break (min)"))
        self.pomo_b_spin = QSpinBox()
        self.pomo_b_spin.setMaximum(999)
        self.pomo_b_spin.setValue(self.pet.settings["pomo_break_min"])
        self.pomo_b_spin.valueChanged.connect(self.on_pomo_b_changed)
        pb_row.addWidget(self.pomo_b_spin)
        int_layout.addLayout(pb_row)
        
        int_group.setLayout(int_layout)
        gen_layout.addWidget(int_group)
        
        # Reminders
        rem_group = QGroupBox("Reminders")
        rem_layout = QVBoxLayout()
        self.rem_input = QLineEdit()
        self.rem_input.setPlaceholderText("What should I remind you?")
        rem_layout.addWidget(self.rem_input)
        
        rem_row = QHBoxLayout()
        self.rem_date = QDateTimeEdit(QDateTime.currentDateTime())
        self.rem_date.setDisplayFormat("dd-MM-yyyy HH:mm")
        rem_row.addWidget(self.rem_date)
        
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self.add_reminder)
        rem_row.addWidget(add_btn)
        rem_layout.addLayout(rem_row)
        
        help_label = QLabel("Nyx displays reminders in a speech bubble above its head. Click the bubble to dismiss it.")
        help_label.setWordWrap(True)
        help_label.setStyleSheet("color: #888;")
        rem_layout.addWidget(help_label)
        rem_group.setLayout(rem_layout)
        gen_layout.addWidget(rem_group)
        gen_layout.addStretch()
        tab_general.setLayout(gen_layout)
        
        # Add Tabs
        self.tabs.addTab(tab_wardrobe, "🎩 Wardrobe")
        self.tabs.addTab(tab_appearance, "🎨 Appearance")
        self.tabs.addTab(tab_general, "⏱️ Timers")
        
        root_layout.addWidget(self.tabs)
        self.setLayout(root_layout)

    def showEvent(self, event):
        super().showEvent(event)
        if hasattr(self, 'rem_date'):
            self.rem_date.setDateTime(QDateTime.currentDateTime())

    def set_accessory(self, acc_key):
        self.pet.settings["accessory"] = acc_key
        save_settings(self.pet.settings)
        self.update_wardrobe_buttons_ui()
        if hasattr(self.pet, 'update_tray_wardrobe_checks'):
            self.pet.update_tray_wardrobe_checks()
        self.pet.update()

    def update_wardrobe_buttons_ui(self):
        current_acc = self.pet.settings.get("accessory", "none")
        for btn, key, icon, name in self.acc_buttons:
            if key == current_acc:
                btn.setStyleSheet("""
                    QPushButton {
                        text-align: left;
                        padding: 8px 12px;
                        background-color: #3949ab;
                        color: #ffffff;
                        border: 2px solid #7986cb;
                        border-radius: 6px;
                        font-size: 11px;
                        font-weight: bold;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        text-align: left;
                        padding: 8px 12px;
                        background-color: #2b2b36;
                        color: #c0c0c0;
                        border: 1px solid #444;
                        border-radius: 6px;
                        font-size: 11px;
                    }
                    QPushButton:hover {
                        background-color: #383848;
                        border: 1px solid #666;
                        color: #ffffff;
                    }
                """)
        acc_data = ACCESSORIES.get(current_acc, ACCESSORIES["none"])
        self.wardrobe_status_label.setText(f"Equipped: {acc_data['icon']} {acc_data['name']}")

    def set_size(self, factor):
        self.pet.settings["scale_factor"] = factor
        self.pet.scale_factor = factor
        self.pet.save_and_apply_settings()
        self.update_size_buttons_ui()
        self.pet.update()

    def update_size_buttons_ui(self):
        curr_scale = round(float(self.pet.settings.get("scale_factor", 3.0)))
        matched_name = "Medium"
        for btn, factor in self.size_buttons:
            is_active = (round(factor) == curr_scale)
            if is_active:
                for name, f in self.size_presets:
                    if round(f) == curr_scale:
                        matched_name = name
                        break
            border_col = "#5c6bc0" if is_active else "#444455"
            border_width = "2px" if is_active else "1px"
            bg_col = "#2a2d3d" if is_active else "#1e1e28"
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {bg_col};
                    color: {'#5c9aff' if is_active else '#FFFFFF'};
                    border: {border_width} solid {border_col};
                    border-radius: 5px;
                    padding: 5px 2px;
                    font-size: 11px;
                    font-weight: {'bold' if is_active else 'normal'};
                }}
                QPushButton:hover {{
                    background-color: #33364a;
                    border: 1px solid #7986cb;
                }}
            """)
        self.size_status_label.setText(f"Active Size: <b>{matched_name}</b>")

    def update_render_controls(self):
        sheet = self.pet.uses_sheet()
        self.coat_group.setTitle("Companion" if sheet else "Cat Coats && Skins")
        self.coat_hint.setVisible(not sheet)
        self.characters.setVisible(sheet)
        if sheet:
            image, data = self.pet.atlas
            strip = QPixmap(350, 70)
            strip.fill(Qt.GlobalColor.transparent)
            painter = QPainter(strip)
            for i, name in enumerate(("IDLE", "PURRING", "TYPING", "SLEEPING", "VIBING")):
                row = data["animations"][name]["row"]
                painter.drawPixmap(QRect(i * 70 - 2, -2, 74, 74), image, QRect(0, row * 80, 80, 80))
            painter.end()
            self.pose_preview.setPixmap(strip)
        self.pose_preview.setVisible(sheet)
        self.color_status_label.setVisible(not sheet)
        for btn, _, _ in self.preset_buttons:
            btn.setVisible(not sheet)
        if hasattr(self.pet, "coat_menu"):
            self.pet.coat_menu.setEnabled(not sheet)
            self.pet.knight_menu.menuAction().setVisible(self.pet.uses_knight())

    def set_character(self, key):
        self.pet.atlas = self.pet.atlases[key]
        self.pet.settings["sprite_character"] = key
        self.pet.sheet_cache.clear()
        self.pet.sheet_action = self.pet.sheet_idle_since = None
        self.set_render_mode(True)

    def set_render_mode(self, sheet):
        self.pet.settings["render_mode"] = "sheet" if sheet else "particles"
        self.pet.knight_preview = None
        self.pet.sprite_state = None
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
        self.pet.settings["matrix_r"] = preset["r"]
        self.pet.settings["matrix_g"] = preset["g"]
        self.pet.settings["matrix_b"] = preset["b"]
        self.pet.settings["matrix_outline_r"] = preset.get("outline_r", 20)
        self.pet.settings["matrix_outline_g"] = preset.get("outline_g", 20)
        self.pet.settings["matrix_outline_b"] = preset.get("outline_b", 20)
        self.pet.settings["matrix_nose_r"] = preset.get("nose_r", 255)
        self.pet.settings["matrix_nose_g"] = preset.get("nose_g", 140)
        self.pet.settings["matrix_nose_b"] = preset.get("nose_b", 165)
        self.update_preset_buttons_ui()
        self.pet.save_and_apply_settings()
        if hasattr(self.pet, 'update_tray_coat_checks'):
            self.pet.update_tray_coat_checks()
        self.pet.update()

    def update_preset_buttons_ui(self):
        curr_preset = self.pet.settings.get("coat_preset", "black")
        if curr_preset == "charcoal":
            curr_preset = "slate"
        matched_info = COAT_PRESETS.get(curr_preset, COAT_PRESETS["black"])
        
        for btn, key, hex_col in self.preset_buttons:
            is_active = (key == curr_preset)
            border_col = "#5c6bc0" if is_active else "#444455"
            border_width = "2px" if is_active else "1px"
            text_col = '#5c9aff' if is_active else ('#18181B' if key == 'calico' else '#FFFFFF')
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {hex_col};
                    color: {text_col};
                    border: {border_width} solid {border_col};
                    border-radius: 5px;
                    padding: 6px 4px;
                    font-size: 11px;
                    font-weight: {'bold' if is_active else 'normal'};
                }}
                QPushButton:hover {{
                    border: 2px solid #88AAFF;
                }}
            """)
        self.color_status_label.setText(f"Active Coat: {matched_info['icon']} <b>{matched_info['name']}</b> ({matched_info['desc']})")
        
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

    def add_reminder(self):
        msg = self.rem_input.text().strip()
        if not msg:
            return
        dt = self.rem_date.dateTime().toPyDateTime()
        
        if "reminders" not in self.pet.settings:
            self.pet.settings["reminders"] = []
            
        self.pet.settings["reminders"].append({
            "time": dt.isoformat(),
            "message": msg
        })
        self.pet.save_and_apply_settings()
        self.rem_input.clear()


class MonitorThread(QThread):
    input_activity = pyqtSignal()
    typing_activity = pyqtSignal()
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
        
        self._mouse_listener = mouse.Listener(on_move=on_move, on_click=on_click)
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


def generate_mochi_sprite(base_matrix, stretch_rows=0):
    if stretch_rows <= 0:
        return base_matrix
    top = base_matrix[:27]     # Rows 0 to 26 (Head, arms, tapering upper waist)
    bottom = base_matrix[28:]  # Rows 28 to end (Tail cap, pelvis, dangling legs)
    
    total_mid_rows = 1 + stretch_rows
    mid = []
    for i in range(total_mid_rows):
        t = i / max(1, total_mid_rows - 1)
        pinch = int(round(math.sin(t * math.pi) * min(2, stretch_rows // 6)))
        left = 6 + pinch
        right = 21 - pinch
        row = "." * left + "W" + "P" * (right - left - 1) + "W" + "." * (32 - right - 1)
        mid.append(row)
        
    return top + mid + bottom

def map_mochi_row(r, stretch_rows=0):
    """Map a rendered mochi-stretched row index back to the canonical DRAGGED row index."""
    if stretch_rows <= 0 or r < 27:
        return r
    if r <= 27 + stretch_rows:
        return 27
    return r - stretch_rows

class PetWidget(QWidget):
    def __init__(self):
        super().__init__()
        
        self.settings = load_settings()
        self.atlases = {key: self.load_atlas(key) for key in SPRITE_CHARACTERS}
        selected = self.settings.get("sprite_character")
        self.atlas = self.atlases.get(selected) if isinstance(selected, str) else None
        if self.atlas is None:
            self.atlas = next((atlas for atlas in self.atlases.values() if atlas), None)
        self.sprite_state = None
        self.sheet_action = None
        self.knight_preview = None
        self.sheet_idle_since = None
        self.sheet_next_idle = "GROOM"
        self.sheet_wave_ready = True
        self.sheet_wave_after = 0
        self.sheet_cache = {}
        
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
        self._track_bubble_timer = None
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
        self.current_frame_index = 0
        self.scale_factor = self.settings["scale_factor"]
        
        self.settings_window = SettingsWindow(self)
        self.initUI()
        
        # Animation loop (50 FPS for fluid physics)
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(20)
        
        # One second logic timer
        self.logic_timer = QTimer(self)
        self.logic_timer.timeout.connect(self.update_logic)
        self.logic_timer.start(1000)
        
        # Start monitoring thread
        self.monitor = MonitorThread()
        self.monitor.input_activity.connect(self.on_input_activity)
        self.monitor.typing_activity.connect(self.on_typing_activity)
        self.monitor.active_window.connect(self.on_active_window)
        self.monitor.spotify_status.connect(self.on_spotify_status)
        self.monitor.track_changed.connect(self.on_track_changed)
        self.monitor.start()

    def cleanup(self):
        for t_attr in ('anim_timer', 'logic_timer', '_purr_timer', '_track_bubble_timer'):
            t = getattr(self, t_attr, None)
            if t:
                t.stop()
        if hasattr(self, 'monitor') and self.monitor:
            self.monitor.stop()

    def save_and_apply_settings(self):
        save_settings(self.settings)

    def initUI(self):
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(500, 440)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clearMask()
        self.apply_window_flags()
        self.setupTray()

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
        
        # Actions
        show_action = QAction("Show", self)
        stretch_action = QAction("Stretch Nyx 🐾", self)
        set_task_action = QAction("Set Pomodoro Task...", self)
        toggle_alarm_action = QAction("Toggle Pomodoro", self)
        set_pin_action = QAction("Set Pinned Message...", self)
        clear_pin_action = QAction("Clear Pinned Message", self)
        
        pin_window_action = QAction("Always on Top", self, checkable=True)
        pin_window_action.setChecked(self.settings.get("always_on_top", True))
        
        settings_action = QAction("Settings...", self)
        quit_action = QAction("Exit Nyx", self)
        
        show_action.triggered.connect(self.show)
        stretch_action.triggered.connect(self.trigger_stretch)
        set_task_action.triggered.connect(self.set_pomodoro_task)
        set_pin_action.triggered.connect(self.prompt_pinned_message)
        clear_pin_action.triggered.connect(self.clear_pinned_message)
        toggle_alarm_action.triggered.connect(self.toggle_alarm)
        pin_window_action.triggered.connect(self.toggle_pin)
        settings_action.triggered.connect(self.settings_window.show)
        quit_action.triggered.connect(QApplication.instance().quit)
        
        # Menu
        # Styled Menu
        tray_menu = QMenu()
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
            QMenu::separator {
                height: 1px;
                background-color: #313145;
                margin: 4px 6px;
            }
        """)
        tray_menu.addAction(show_action)
        tray_menu.addAction(stretch_action)
        self.knight_menu = tray_menu.addMenu("Knight moves")
        knight = self.atlases["knight"]
        if knight:
            animations = knight[1]["animations"]
            for key in (*KNIGHT_MOVES, *(k for k in animations if k not in KNIGHT_MOVES)):
                if key == "IDLE":
                    self.knight_menu.addSeparator()
                action = self.knight_menu.addAction(animations[key]["title"])
                action.triggered.connect(lambda checked, move=key: self.play_knight_move(move))
        self.knight_menu.menuAction().setVisible(self.uses_knight())
        
        # Wardrobe Submenu
        wardrobe_menu = tray_menu.addMenu("Wardrobe 🎩")
        self.tray_wardrobe_actions = {}
        wardrobe_items = [
            ("none", ("None", "❌")),
            ("crown", ("Golden Crown", "👑")),
            ("wizard", ("Wizard Hat", "🧙")),
            ("party", ("Party Hat", "🎉")),
        ]
        for k, info in wardrobe_items:
            act = QAction(f"{info[1]}  {info[0]}", self)
            act.setCheckable(True)
            act.setChecked(self.settings.get("accessory", "none") == k)
            act.triggered.connect(lambda checked, acc_k=k: self.set_accessory_from_tray(acc_k))
            wardrobe_menu.addAction(act)
            self.tray_wardrobe_actions[k] = act

        # Coat Presets Submenu
        coat_menu = tray_menu.addMenu("Coat Presets 🐾")
        self.coat_menu = coat_menu
        coat_menu.setEnabled(not self.uses_sheet())
        self.tray_coat_actions = {}
        for k, info in COAT_PRESETS.items():
            act = QAction(f"{info['icon']}  {info['name']}", self)
            act.setCheckable(True)
            act.setChecked(self.settings.get("coat_preset", "black") == k)
            act.triggered.connect(lambda checked, coat_k=k: self.set_coat_preset_from_tray(coat_k))
            coat_menu.addAction(act)
            self.tray_coat_actions[k] = act

        tray_menu.addSeparator()
        tray_menu.addAction(pin_window_action)
        tray_menu.addSeparator()
        tray_menu.addAction(set_task_action)
        tray_menu.addAction(toggle_alarm_action)
        tray_menu.addSeparator()
        tray_menu.addAction(set_pin_action)
        tray_menu.addAction(clear_pin_action)
        tray_menu.addSeparator()
        tray_menu.addAction(settings_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()



    def set_accessory_from_tray(self, acc_key):
        self.settings["accessory"] = acc_key
        save_settings(self.settings)
        self.update_tray_wardrobe_checks()
        if hasattr(self, 'settings_window') and self.settings_window and self.settings_window.isVisible():
            self.settings_window.update_wardrobe_buttons_ui()
        self.update()

    def update_tray_wardrobe_checks(self):
        curr = self.settings.get("accessory", "none")
        if hasattr(self, 'tray_wardrobe_actions'):
            for k, act in self.tray_wardrobe_actions.items():
                act.setChecked(k == curr)

    def set_coat_preset_from_tray(self, coat_key):
        if hasattr(self, 'settings_window') and self.settings_window:
            self.settings_window.set_coat_preset(coat_key)
        else:
            if coat_key in COAT_PRESETS:
                p = COAT_PRESETS[coat_key]
                self.settings["coat_preset"] = coat_key
                self.settings["matrix_r"] = p["r"]
                self.settings["matrix_g"] = p["g"]
                self.settings["matrix_b"] = p["b"]
                self.settings["matrix_outline_r"] = p.get("outline_r", 20)
                self.settings["matrix_outline_g"] = p.get("outline_g", 20)
                self.settings["matrix_outline_b"] = p.get("outline_b", 20)
                self.settings["matrix_nose_r"] = p.get("nose_r", 255)
                self.settings["matrix_nose_g"] = p.get("nose_g", 140)
                self.settings["matrix_nose_b"] = p.get("nose_b", 165)
                save_settings(self.settings)
                self.update_tray_coat_checks()
                self.update()

    def update_tray_coat_checks(self):
        curr = self.settings.get("coat_preset", "black")
        if curr == "charcoal":
            curr = "slate"
        if hasattr(self, 'tray_coat_actions'):
            for k, act in self.tray_coat_actions.items():
                act.setChecked(k == curr)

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
            self.show()
            if hasattr(self, 'tray_icon'):
                self.tray_icon.show()

    # --- Productivity Prompts ---
    def set_pomodoro_task(self):
        task, ok = QInputDialog.getText(self, "Set Task", "What are you working on right now?")
        if ok:
            self.current_task = task.strip()
            self.settings["pomodoro_enabled"] = True
            self.save_and_apply_settings()
            if hasattr(self, 'settings_window') and hasattr(self.settings_window, 'pomo_cb'):
                self.settings_window.pomo_cb.blockSignals(True)
                self.settings_window.pomo_cb.setChecked(True)
                self.settings_window.pomo_cb.blockSignals(False)
            self.pomo_active = True
            self.pomo_mode = "focus"
            self.pomo_seconds = max(1, self.settings.get("pomo_focus_min", 25)) * 60
            self.update()

    def toggle_pin(self, checked):
        self.settings["always_on_top"] = checked
        self.save_and_apply_settings()
        self.apply_window_flags()

    def prompt_pinned_message(self):
        text, ok = QInputDialog.getText(self, "Pinned Message", "Enter your reminder:")
        if ok and text.strip():
            self.pinned_message = text.strip()
            self.update()

    def clear_pinned_message(self):
        self.pinned_message = ""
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
        self.update()

    def wake_up(self):
        if self.state == "SLEEPING":
            self.state = "WAKING"
            self.waking_frames = 15  # ~300ms waking blink transition at 50 FPS
            self.is_blinking = True
            if hasattr(self, 'sleeping_zzzs'):
                self.sleeping_zzzs.clear()
            self.current_frame_index = 0

    # --- Signals ---
    def on_input_activity(self):
        self.idle_time = 0
        if self.state == "SLEEPING":
            self.wake_up()
        self.update()
            
    def on_typing_activity(self):
        if not self.settings.get("react_to_typing", True):
            return
        self.idle_time = 0
        if self.state == "SLEEPING":
            self.wake_up()
        self.is_typing = True
        if self.state != "WAKING":
            # Crucial: NEVER blink while typing unless waking up!
            self.is_blinking = False
            self.blink_timer = random.randint(300, 500)
        # Hold keycaps for ~700ms after keystroke
        self.typing_timer = 24
        self.sprite_paw ^= 1
        self.sprite_start = self.tick_count
        
        # Calculate WPM over 3.0 second sliding window
        now = time.time()
        self.keystroke_times.append(now)
        self.keystroke_times = [t for t in self.keystroke_times if now - t <= 3.0]
        # Require at least 6 keys over >= 1.2s to establish actual sustained typing speed
        if len(self.keystroke_times) >= 6:
            dt = now - self.keystroke_times[0]
            if dt >= 1.2:
                self.current_wpm = (len(self.keystroke_times) / 5.0) / (dt / 60.0)
            else:
                self.current_wpm = 0.0
        else:
            self.current_wpm = 0.0

        # Trigger angry red mode ONLY when sustained typing speed strictly exceeds 60 WPM!
        if self.current_wpm >= 60.0:
            self.is_angry = True
            self.typing_heat = min(1.0, getattr(self, 'typing_heat', 0.0) + 0.15)
        else:
            self.is_angry = False
        
        # Immediately alternate paw on key press for responsive tactile feel
        if hasattr(self, 'current_frame_index'):
            self.current_frame_index = (self.current_frame_index + 1) % 2
        self.update()
        
    def play_alarm_sound(self):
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
        self.track_bubble_message = msg
        self.update()
        if hasattr(self, '_track_bubble_timer') and self._track_bubble_timer:
            self._track_bubble_timer.stop()
        self._track_bubble_timer = QTimer(self)
        self._track_bubble_timer.setSingleShot(True)
        self._track_bubble_timer.timeout.connect(self.clear_track_bubble)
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
        if getattr(self, 'is_dragging', False):
            return
        if hasattr(self, '_purr_timer') and self._purr_timer:
            self._purr_timer.stop()
        self.is_petting = False
        self.state = "STRETCHING"
        self.current_frame_index = 0
        self.idle_time = 0
        self.stretch_cycles_left = 3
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
    def update_logic(self):
        if getattr(self, 'active_app_state', '') in ["WATCHING", "VIBING"]:
            self.idle_time = 0
            if self.state == "SLEEPING":
                self.wake_up()
        elif self.state not in ("DRAGGED", "STRETCHING", "PURRING", "WAKING"):
            self.idle_time += 1
            if self.idle_time > self.SLEEP_THRESHOLD and self.state != "SLEEPING":
                self.state = "SLEEPING"
                self.current_frame_index = 0

        # Reminders
        now = datetime.now()
        reminders_to_keep = []
        for r in self.settings.get("reminders", []):
            try:
                rt = datetime.fromisoformat(r["time"])
                if now >= rt:
                    self.pinned_message = r['message']
                    self.play_alarm_sound()
                else:
                    reminders_to_keep.append(r)
            except Exception:
                pass
        
        if len(reminders_to_keep) != len(self.settings.get("reminders", [])):
            self.settings["reminders"] = reminders_to_keep
            self.save_and_apply_settings()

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
                self.pinned_message = "Drink some water!"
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
                        self._show_temp_bubble("⏰ Focus Done!\nTime for a break ☕", 5500)
                    else:
                        self.pomo_active = False
                        self.pinned_message = "⏰ POMODORO DONE! ⏰"
                else:
                    self.pomo_active = False
                    self.pomo_mode = "focus"
                    self.pinned_message = "⏰ Break Over! Ready to focus!"

    def update_animation(self):
        self.tick_count += 1
        self.update_sheet_action()
        
        if hasattr(self, 'hearts'):
            for h in self.hearts:
                h[1] -= h[3]
                h[2] -= 3.5
                h[0] += math.sin(h[1] * 0.12) * 0.6
            self.hearts = [h for h in self.hearts if h[2] > 0]
            
            if hasattr(self, 'is_petting') and self.is_petting and len(self.hearts) < 2 and self.tick_count % 30 == 0:
                self.hearts.append([random.randint(-10, 10), random.randint(-30, -18), 255.0, random.uniform(0.8, 1.3)])

        anim_name = self.get_current_animation_name()
        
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
                note_symbols = ["♫", "♪", "♬", "♩"]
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

        # Fluid per-state animation speeds
        speed = 10
        if anim_name == "TYPING":
            speed = 1 if getattr(self, 'is_angry', False) else 2
        elif anim_name == "IDLE":
            speed = 14 # ~280ms per frame (calm 1.1s breathing and tail sway loop)
        elif anim_name == "DRAGGED":
            speed = 6  # ~120ms per frame (lively leg kicking and tail wiggle)
        elif anim_name == "SLEEPING":
            speed = 20 # ~400ms per frame (peaceful deep breathing)
        elif anim_name == "PURRING":
            speed = 8  # ~160ms per frame (soft purring vibration and breathing swell)
        elif anim_name == "VIBING":
            speed = 7  # ~140ms per frame (energetic rhythmic beat bounce)
        elif anim_name == "WATCHING":
            speed = 16 # ~320ms per frame (calm, attentive screen gazing)
        elif anim_name == "STRETCHING":
            speed = 10 # ~200ms per frame (smooth satisfying cat stretch)
            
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

        # Update WPM sliding window
        now = time.time()
        self.keystroke_times = [t for t in self.keystroke_times if now - t <= 3.0]
        if len(self.keystroke_times) >= 6:
            dt = now - self.keystroke_times[0]
            if dt >= 1.2:
                self.current_wpm = (len(self.keystroke_times) / 5.0) / (dt / 60.0)
            else:
                self.current_wpm = 0.0
        else:
            self.current_wpm = 0.0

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

        # Advance frames for multi-frame animations (typing steps via keystrokes)
        if anim_name != "TYPING":
            if self.tick_count % speed == 0:
                anim_list_len = len(MATRIX_FRAMES.get(anim_name, [0]))
                if anim_name == "STRETCHING":
                    next_idx = self.current_frame_index + 1
                    if next_idx >= anim_list_len:
                        self.stretch_cycles_left = getattr(self, 'stretch_cycles_left', 1) - 1
                        if self.stretch_cycles_left <= 0:
                            self.state = "IDLE"
                            self.current_frame_index = 0
                        else:
                            self.current_frame_index = 0
                    else:
                        self.current_frame_index = next_idx
                else:
                    self.current_frame_index = (self.current_frame_index + 1) % max(1, anim_list_len)

        if self.typing_timer > 0:
            self.typing_timer -= 1
            if self.typing_timer == 0:
                self.is_typing = False
                self.current_frame_index = 0
                
        self.update() 

    # --- Drawing ---
    def get_matrix_pixel_color(self, coat, anim_name, r, c, char, cat_body_color, custom_r, custom_g, custom_b, frame_idx=0):
        if char == '.':
            return None

        # 1. Non-body matrix elements (keycaps, headphones, zzzs, dark pupils)
        if char in ['K', 'k', 'D', 'M', 'B', 'Z']:
            return MATRIX_COLORS.get(char)

        # 2. Outer outline and whiskers
        if char == 'W':
            # For calico in sleeping pose, the closed eye on the black patch is white, and on orange is dark
            if coat == 'calico' and anim_name == 'SLEEPING':
                if r in [9, 10] and (16 <= c <= 20):
                    return QColor(255, 255, 255)
                elif r in [9, 10] and (5 <= c <= 9):
                    return QColor(24, 24, 27)
            return MATRIX_COLORS.get('W', QColor(255, 255, 255))

        # 3. Eye Pupil Handling across all coats (dark pupils with cute specular glints)
        if is_eye_pupil(anim_name, r, c):
            # Specular anime glint in top-left of pupil
            if anim_name in ['IDLE', 'VIBING', 'WATCHING'] and r == 9 and c in [7, 18]:
                return QColor(255, 255, 255)
            elif anim_name in ['TYPING', 'TYPING_MUSIC'] and r == 12 and c in [12, 21]:
                return QColor(255, 255, 255)
            elif anim_name == 'DRAGGED' and r == 9 and c in [7, 19]:
                return QColor(255, 255, 255)
            return QColor(24, 24, 27)

        # 4. Cute Pink Nose & Shading
        if char == 'N':
            return MATRIX_COLORS.get('N', QColor(255, 140, 165))
        if char == 'S':
            return MATRIX_COLORS.get('S', QColor(20, 20, 20))

        # Keep 3D keycap border pixels crisp dark charcoal across all coats while typing
        if anim_name in ["TYPING", "TYPING_MUSIC"] and char == 'P' and is_typing_keycap_bevel(frame_idx, r, c):
            return MATRIX_COLORS.get('D', QColor(34, 34, 34))

        # 5. Solid Dark Coats (Black, Slate, Navy, Espresso)
        if coat not in ['tuxedo', 'ginger', 'calico']:
            if char == 'L':
                return QColor(min(255, custom_r + 20), min(255, custom_g + 20), min(255, custom_b + 20))
            elif char == 'D':
                return QColor(max(0, custom_r - 20), max(0, custom_g - 20), max(0, custom_b - 20))
            return cat_body_color

        # 6. Tuxedo Skin: Sleek black with organic chest bib, belly stream, and white mittens
        if coat == 'tuxedo':
            is_white = False
            if anim_name in ["IDLE", "VIBING", "WATCHING", "PURRING"]:
                # Organic white throat, chest bib, and belly stream
                if (r in [14, 15] and 11 <= c <= 15) or \
                   (r in [16, 17, 18] and 9 <= c <= 17) or \
                   (r in [19, 20, 21] and 10 <= c <= 16) or \
                   (r in [22, 23, 24] and 11 <= c <= 15) or \
                   (r == 25 and 12 <= c <= 14):
                    is_white = True
                # White mittens / socks on paws
                elif (29 <= r <= 32 and ((8 <= c <= 12) or (15 <= c <= 19))):
                    is_white = True
                elif (r in [28, 29] and 20 <= c <= 24):
                    is_white = True
            elif anim_name in ["TYPING", "TYPING_MUSIC"]:
                # Sleek tapered white chest ascot cleanly below the chin
                if (r == 18 and 19 <= c <= 20) or \
                   (r in [19, 20] and 18 <= c <= 21) or \
                   (r in [21, 22] and 19 <= c <= 20) or \
                   (r == 23 and c == 19):
                    is_white = True
                # Frame-accurate rounded white mittens on the active typing paws
                elif frame_idx == 0:
                    if (r == 30 and 12 <= c <= 16) or \
                       (31 <= r <= 32 and 11 <= c <= 17) or \
                       (r == 33 and 12 <= c <= 16):
                        is_white = True
                else:
                    if (r == 25 and 12 <= c <= 15) or \
                       (26 <= r <= 28 and 11 <= c <= 16) or \
                       (r == 29 and 12 <= c <= 15):
                        is_white = True
                    elif (r == 32 and 23 <= c <= 27) or \
                         (33 <= r <= 35 and 22 <= c <= 28) or \
                         (r == 36 and 23 <= c <= 27):
                        is_white = True
            elif anim_name == "DRAGGED":
                if (15 <= r <= 23 and 10 <= c <= 17):
                    is_white = True
                if (34 <= r <= 38 and ((6 <= c <= 10) or (17 <= c <= 21))):
                    is_white = True
            elif anim_name == "SLEEPING":
                if (16 <= r <= 22 and 10 <= c <= 16):
                    is_white = True
                if (r in [27, 28, 29] and 11 <= c <= 15):
                    is_white = True
                elif (29 <= r <= 32 and ((8 <= c <= 12) or (15 <= c <= 19))):
                    is_white = True
            elif anim_name == "STRETCHING":
                if (18 <= r <= 24 and 11 <= c <= 16):
                    is_white = True
                if (r in [30, 31] and ((10 <= c <= 14) or (20 <= c <= 24))):
                    is_white = True

            if is_white:
                return QColor(255, 255, 255)
            return cat_body_color

        # 7. Ginger Tabby Skin: Full orange body with rich dark brown tiger/tabby stripes
        if coat == 'ginger':
            g_orange = cat_body_color if (getattr(self, 'is_angry', False) and getattr(self, 'typing_heat', 0.0) > 0.35) else QColor(235, 120, 30)
            g_brown = QColor(120, 48, 14)

            # Protected eye zone (eyes stay clean with bright orange frame)
            if is_eye_protected_zone(anim_name, r, c):
                return g_orange

            is_stripe = False
            if anim_name in ["IDLE", "VIBING", "WATCHING", "PURRING"]:
                # Forehead stripes (above eyes)
                if (r == 4 and ((10 <= c <= 12) or (14 <= c <= 16))) or \
                   (r == 5 and 10 <= c <= 16) or \
                   (r == 6 and 12 <= c <= 14):
                    is_stripe = True
                # Cheeks / whisker bars
                elif (r in [9, 11] and ((3 <= c <= 5) or (21 <= c <= 23))):
                    is_stripe = True
                # Body & flank tiger stripes
                elif (r in [17, 18] and ((8 <= c <= 11) or (15 <= c <= 18))) or \
                     (r in [20, 21] and ((6 <= c <= 9) or (16 <= c <= 20))) or \
                     (r in [23, 24] and ((6 <= c <= 9) or (17 <= c <= 21))) or \
                     (r in [26, 27] and ((7 <= c <= 10) or (17 <= c <= 22))):
                    is_stripe = True
                # Tail tiger rings
                elif (r in [18, 21, 24, 27] and 24 <= c <= 29):
                    is_stripe = True
                # Leg bars
                elif (r == 29 and ((8 <= c <= 11) or (15 <= c <= 18))):
                    is_stripe = True

            elif anim_name in ["TYPING", "TYPING_MUSIC"]:
                # Subtle tabby forehead crown above eyes
                if (r in [4, 5] and c in [14, 15, 17, 19, 20]) or \
                   (r == 6 and 15 <= c <= 19):
                    is_stripe = True
                # Clean symmetric cheek bars outside eye protected zone
                elif (r in [13, 15] and 6 <= c <= 8) or \
                     (r in [12, 14] and 27 <= c <= 29):
                    is_stripe = True
                # Natural arched back & shoulder tiger stripes
                elif (r in [17, 18] and 25 <= c <= 33) or \
                     (r in [20, 21] and 26 <= c <= 35) or \
                     (r in [23, 24] and 27 <= c <= 36) or \
                     (r in [26, 27] and 30 <= c <= 36):
                    is_stripe = True
                # Tail tiger rings (consistent across both tail frames)
                elif (r in [10, 12, 14, 16] and c >= 39):
                    is_stripe = True

            elif anim_name == "DRAGGED":
                if (r in [4, 5] and 11 <= c <= 17): is_stripe = True
                if (r in [17, 20, 23, 26] and 8 <= c <= 19): is_stripe = True
                if (r in [29, 31] and 24 <= c <= 28): is_stripe = True
                if (r in [34, 36] and ((7 <= c <= 9) or (18 <= c <= 20))): is_stripe = True
            elif anim_name == "SLEEPING":
                if (r in [4, 5] and 11 <= c <= 17): is_stripe = True
                if (r in [19, 22, 25] and 12 <= c <= 22): is_stripe = True
                if (r in [19, 22, 25] and 24 <= c <= 28): is_stripe = True
            elif anim_name == "STRETCHING":
                if (r in [6, 7] and 12 <= c <= 18): is_stripe = True
                if (r in [16, 20, 24] and 28 <= c <= 42): is_stripe = True

            if is_stripe:
                return g_brown
            return g_orange

        # 8. Calico Skin: Abstract Fluid Organic Blotches & Marbled Patches
        if coat == 'calico':
            c_grey = QColor(218, 222, 228)
            c_orange = QColor(230, 115, 30)
            c_black = QColor(28, 28, 32)

            if anim_name in ["IDLE", "VIBING", "WATCHING", "PURRING", "SLEEPING"]:
                # 1. Left Ear & Temple (Orange) - organic curved contour
                if (1 <= r <= 3 and 6 <= c <= 9): return c_orange
                if (4 <= r <= 6 and 5 <= c <= 13): return c_orange
                if (7 <= r <= 9 and 4 <= c <= 11): return c_orange
                if (10 <= r <= 14 and 4 <= c <= 8): return c_orange
                # Cute abstract chin/muzzle splash
                if (13 <= r <= 15 and 9 <= c <= 11): return c_orange

                # 2. Right Ear & Temple (Black) - asymmetric jagged crest
                if (1 <= r <= 3 and 18 <= c <= 21): return c_black
                if (4 <= r <= 6 and 16 <= c <= 22): return c_black
                if (7 <= r <= 10 and 17 <= c <= 25): return c_black
                if (11 <= r <= 14 and 19 <= c <= 24): return c_black

                # 3. Torso Abstract Blotches:
                # Flowing Orange left shoulder & flank sweep
                if (15 <= r <= 17 and 5 <= c <= 10): return c_orange
                if (18 <= r <= 21 and 5 <= c <= 12): return c_orange
                if (20 <= r <= 23 and 6 <= c <= 14): return c_orange

                # Bold Black right shoulder mantle
                if (16 <= r <= 19 and 13 <= c <= 22): return c_black
                if (19 <= r <= 21 and 16 <= c <= 23): return c_black

                # Lower-left flank & hip Black splash
                if (23 <= r <= 27 and 4 <= c <= 11): return c_black

                # Abstract Orange floating island on lower belly
                if (24 <= r <= 26 and 13 <= c <= 15): return c_orange

                # Lower-right flank & hip Orange sweep
                if (22 <= r <= 27 and 17 <= c <= 25): return c_orange

                # Paws: Left black sock, Right orange sock
                if (27 <= r <= 32 and 8 <= c <= 12): return c_black
                if (27 <= r <= 32 and 15 <= c <= 19): return c_orange

                # Tail: 3 abstract segments
                if (16 <= r <= 19 and 25 <= c <= 30): return c_orange
                if (20 <= r <= 23 and 25 <= c <= 30): return c_black
                if (24 <= r <= 26 and 24 <= c <= 30): return c_orange

                return c_grey

            elif anim_name in ["TYPING", "TYPING_MUSIC"]:
                # 1. Left Ear & Left Cheek (Orange) - curved contour including full whiskers
                if (0 <= r <= 3 and 11 <= c <= 16): return c_orange
                if (4 <= r <= 6 and 10 <= c <= 15): return c_orange
                if (7 <= r <= 10 and 8 <= c <= 13): return c_orange
                if (11 <= r <= 17 and 5 <= c <= 14): return c_orange

                # 2. Right Ear & Temple (Black) - wraps ear & temple cleanly without vertical bar
                if (0 <= r <= 3 and 22 <= c <= 28): return c_black
                if (4 <= r <= 7 and 20 <= c <= 29): return c_black
                if (8 <= r <= 11 and 23 <= c <= 31): return c_black
                if (12 <= r <= 14 and 25 <= c <= 32): return c_black

                # 3. Playful asymmetrical Calico Paw Socks (frame-accurate)
                if frame_idx == 0 and (28 <= r <= 34 and 10 <= c <= 18): return c_black
                if frame_idx == 1 and (26 <= r <= 29 and 10 <= c <= 17): return c_black
                if frame_idx == 1 and (31 <= r <= 36 and 21 <= c <= 28): return c_orange

                # 4. Left shoulder & upper left arm (Orange)
                if (18 <= r <= 27 and 11 <= c <= 17): return c_orange

                # 5. Bold Black saddle arching across shoulder & mid-back
                if (16 <= r <= 18 and 24 <= c <= 32): return c_black
                if (19 <= r <= 22 and 21 <= c <= 30): return c_black
                if (23 <= r <= 25 and 21 <= c <= 27): return c_black

                # 6. Warm Orange flank sweeping cleanly down the hip behind right keycap
                if (r == 19 and 32 <= c <= 38): return c_orange
                if (20 <= r <= 22 and 30 <= c <= 38): return c_orange
                if (23 <= r <= 27 and 28 <= c <= 39): return c_orange
                if (28 <= r <= 36 and 32 <= c <= 39): return c_orange

                # 7. Tail (3-part calico)
                if (9 <= r <= 11 and c >= 38): return c_black
                if (12 <= r <= 14 and c >= 38): return c_orange
                if (15 <= r <= 18 and c >= 38): return c_grey

                return c_grey

            elif anim_name == "DRAGGED":
                # Head:
                if (1 <= r <= 4 and 6 <= c <= 9): return c_orange
                if (5 <= r <= 9 and 5 <= c <= 12): return c_orange
                if (10 <= r <= 14 and 4 <= c <= 10): return c_orange

                if (1 <= r <= 4 and 18 <= c <= 21): return c_black
                if (5 <= r <= 9 and 17 <= c <= 23): return c_black
                if (10 <= r <= 14 and 18 <= c <= 24): return c_black

                # Torso:
                if (15 <= r <= 20 and 5 <= c <= 11): return c_orange
                if (20 <= r <= 28 and 4 <= c <= 12): return c_black

                if (16 <= r <= 21 and 15 <= c <= 23): return c_black
                if (21 <= r <= 28 and 13 <= c <= 23): return c_orange

                # Dangling legs:
                if (29 <= r <= 38 and 6 <= c <= 11): return c_orange
                if (29 <= r <= 38 and 16 <= c <= 21): return c_black

                # Tail
                if (27 <= r <= 34 and 23 <= c <= 30): return c_black

                return c_grey

            elif anim_name == "STRETCHING":
                # Head:
                if (2 <= r <= 5 and 7 <= c <= 11): return c_orange
                if (6 <= r <= 11 and 6 <= c <= 12): return c_orange
                if (12 <= r <= 22 and 5 <= c <= 12): return c_orange

                if (2 <= r <= 5 and 18 <= c <= 22): return c_black
                if (6 <= r <= 11 and 18 <= c <= 24): return c_black
                if (12 <= r <= 22 and 18 <= c <= 24): return c_black

                # Arched back & rump:
                if (5 <= r <= 23 and 24 <= c <= 35): return c_orange
                if (5 <= r <= 25 and 36 <= c <= 48): return c_black

                # Paws:
                if (27 <= r <= 33 and 9 <= c <= 14): return c_orange
                if (27 <= r <= 33 and 16 <= c <= 23): return c_black
                if (27 <= r <= 33 and 28 <= c <= 35): return c_orange
                if (27 <= r <= 33 and 38 <= c <= 46): return c_black

                # Tail
                if (3 <= r <= 9 and 44 <= c <= 53): return c_black
                if (10 <= r <= 14 and 44 <= c <= 53): return c_orange

                return c_grey

        return cat_body_color

    @staticmethod
    def load_atlas(character="nyx"):
        directory = os.path.join(RESOURCE_DIR, "sprites")
        try:
            with open(os.path.join(directory, character + ".json"), encoding="utf8") as file:
                data = json.load(file)
            image = QPixmap(os.path.join(directory, character + ".png"))
            if image.isNull() or not isinstance(data, dict):
                return None
            w, h = data["frameWidth"], data["frameHeight"]
            if (w, h) != (80, 80) or data["anchor"] != [40, 76]:
                return None
            tiles = []
            eye_size = {"toothless": (28, 10), "knight": (20, 10)}.get(character, (7, 7))
            for encoded in data["gaze"]:
                tile = QPixmap()
                if (not tile.loadFromData(base64.b64decode(encoded), "PNG")
                        or (tile.width(), tile.height()) != eye_size):
                    return None
                tiles.append(tile)
            if len(tiles) != 18:
                return None
            data["gaze"] = tiles
            required = (*MATRIX_FRAMES, "GROOM", "YAWN", "WAVE")
            if character == "knight":
                required += KNIGHT_MOVES
            for name in required:
                anim = data["animations"][name]
                if character == "knight" and not isinstance(anim.get("title"), str):
                    return None
                eyes = anim["eyes"]
                if (not isinstance(eyes, list) or len(eyes) != 12 or any(
                        v is not None and (type(v) is not int or not 0 <= v <= 73)
                        for v in eyes)):
                    return None
                times = anim["durationsMs"]
                heads = anim["head"]
                if (not isinstance(heads, list) or len(heads) != 12
                        or any(not isinstance(pt, list) or len(pt) != 2
                               or any(type(v) is not int or not 0 <= v < 80 for v in pt)
                               for pt in heads)):
                    return None
                row = anim["row"]
                if (not isinstance(row, int) or row < 0 or (row + 1) * h > image.height()
                        or not isinstance(times, list) or len(times) != 12 or 12 * w > image.width()
                        or any(type(t) is not int or t <= 0 for t in times)):
                    return None
            return image, data
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def uses_sheet(self):
        return self.settings.get("render_mode") == "sheet" and self.atlas is not None

    def uses_knight(self):
        return self.uses_sheet() and self.atlas is self.atlases["knight"]

    def play_knight_move(self, move):
        if not self.uses_knight():
            return
        self.knight_preview = move
        self.sheet_action = self.sheet_idle_since = self.sprite_state = None
        times = self.atlas[1]["animations"][move]["durationsMs"]
        self.preview_end = self.tick_count + math.ceil(sum(times) / 20)
        self.update()

    def update_sheet_action(self):
        # Idle flourishes never own the main state machine or block input.
        if self.knight_preview:
            if self.tick_count < self.preview_end and self.state != "DRAGGED" and not self.is_typing:
                return
            self.knight_preview = None
            self.sprite_state = None
        if not self.uses_sheet() or self.get_current_animation_name() != "IDLE" or self.state != "IDLE":
            self.sheet_action = self.sheet_idle_since = None
            return
        now = self.tick_count
        if self.sheet_idle_since is None:
            self.sheet_idle_since = now
        if self.sheet_action:
            if now < self.sheet_action_end:
                return
            self.sheet_action = None
            self.sheet_idle_since = now

        ps = max(2, int(self.scale_factor))
        delta = self.mapFromGlobal(QCursor.pos()) - QPoint(self.width() // 2 - 5 * ps,
                                                           self.height() // 2 - 4 * ps)
        distance = math.hypot(delta.x(), delta.y()) / ps
        if distance > 34:
            self.sheet_wave_ready = True
        if distance < 22 and self.sheet_wave_ready and now >= self.sheet_wave_after:
            self.sheet_action = "WAVE"
            self.sheet_wave_ready = False
            self.sheet_wave_after = now + 300
        elif now - self.sheet_idle_since >= 500:
            self.sheet_action = self.sheet_next_idle
            self.sheet_next_idle = "YAWN" if self.sheet_action == "GROOM" else "GROOM"
        if self.sheet_action:
            durations = self.atlas[1]["animations"][self.sheet_action]["durationsMs"]
            self.sheet_action_end = now + math.ceil(sum(durations) / 20)

    @staticmethod
    def gaze_direction(dx, dy):
        distance = math.hypot(dx, dy)
        if distance <= 12:
            return 4
        # Same angular sectors as the matrix renderer, quantized to one pixel.
        step_x = int(math.copysign(1, dx)) if abs(dx) > distance * .35 else 0
        step_y = int(math.copysign(1, dy)) if abs(dy) > distance * .35 else 0
        return 4 + step_x + 3 * step_y

    def sheet_frame(self, name, frame, direction):
        key = name, frame, direction
        if key not in self.sheet_cache:
            atlas, data = self.atlas
            anim = data["animations"][name]
            w, h = data["frameWidth"], data["frameHeight"]
            pixmap = atlas.copy(frame * w, anim["row"] * h, w, h)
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
            if len(self.sheet_cache) >= 128:
                self.sheet_cache.pop(next(iter(self.sheet_cache)))
            self.sheet_cache[key] = pixmap
        return self.sheet_cache[key]

    def draw_sheet(self, painter, name, cx, floor_y, ps):
        _, data = self.atlas
        if self.knight_preview:
            name = self.knight_preview
        elif name == "IDLE" and self.sheet_action and self.state == "IDLE":
            name = self.sheet_action
        if not self.knight_preview and name == "TYPING" and getattr(self, "is_listening_to_music", False):
            name = "TYPING_MUSIC"
        if name != self.sprite_state:
            self.sprite_state = name
            self.sprite_start = self.tick_count
        anim = data["animations"][name]
        times = anim["durationsMs"]
        elapsed = (self.tick_count - self.sprite_start) * 20
        elapsed = elapsed % sum(times) if anim["loop"] else min(elapsed, sum(times) - 1)
        frame = 0
        while elapsed >= times[frame]:
            elapsed -= times[frame]
            frame += 1
        if name.startswith("TYPING") and not self.knight_preview:
            # Match the initial key strike, then continue tapping while typing.
            frame = (frame + self.sprite_paw * 3) % len(times)
        w, h = data["frameWidth"], data["frameHeight"]
        ax, ay = data["anchor"]
        # Two atlas pixels per original desktop grid unit.
        x, y = cx - ax * ps // 2, floor_y - ay * ps // 2
        if name == "DRAGGED":
            y -= int(self.lift_offset)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        head_x, head_y = anim["head"][frame]
        top = anim["eyes"][frame]
        direction = 4
        if top is not None:
            center = painter.transform().map(QPoint(x + head_x * ps // 2,
                                                     y + (head_y + top + data["gaze"][0].height() // 2) * ps // 2))
            delta = self.mapFromGlobal(QCursor.pos()) - center
            direction = self.gaze_direction(delta.x(), delta.y())
        painter.drawPixmap(QRect(x, y, w * ps // 2, h * ps // 2),
                           self.sheet_frame(name, frame, direction))
        # Existing hats are centered 13 grid units from the matrix origin.
        return x + (head_x - 26) * ps // 2, y + head_y * ps // 2

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        cx = self.width() // 2
        cy = self.height() // 2
        
        anim_name = self.get_current_animation_name()
        frames_dict = MATRIX_FRAMES
        
        if anim_name not in frames_dict:
            anim_name = "IDLE"
        anim_list = frames_dict.get(anim_name, frames_dict["IDLE"])
        if anim_name == "TYPING" and getattr(self, 'is_listening_to_music', False):
            anim_list = frames_dict.get("TYPING_MUSIC", anim_list)
        if self.current_frame_index >= len(anim_list):
            self.current_frame_index = 0
        
        frame_data = list(anim_list[self.current_frame_index])
        
        grid_w = len(frame_data[0])
        grid_h = len(frame_data)
        # High fidelity pixel sizing
        pixel_size = max(2, int(self.scale_factor))
        scale_r = pixel_size / 3.0
        floor_y = cy + int(16 * pixel_size)
        
        stretch_rows_int = 0
        if anim_name == "DRAGGED":
            stretch_rows_int = int(getattr(self, 'current_stretch_rows', 0.0))
            active_drag_frame = anim_list[self.current_frame_index % len(anim_list)]
            frame_data = generate_mochi_sprite(active_drag_frame, stretch_rows_int)
            grid_w = len(frame_data[0])
            grid_h = len(frame_data)
            dest_width = grid_w * pixel_size
            dest_height = grid_h * pixel_size
            dest_x = cx - (dest_width // 2)
            dest_y = int(floor_y - dest_height - getattr(self, 'lift_offset', 0.0))
        else:
            frame_data = list(anim_list[self.current_frame_index])
            grid_w = len(frame_data[0])
            grid_h = len(frame_data)
            dest_width = grid_w * pixel_size
            dest_height = grid_h * pixel_size
            dest_x = cx - (dest_width // 2)
            dest_y = floor_y - dest_height
            
        # Override body, outline, and cute pink colors from settings
        custom_r = self.settings.get("matrix_r", 26)
        custom_g = self.settings.get("matrix_g", 26)
        custom_b = self.settings.get("matrix_b", 26)
        
        # ANGRY RED MODE ONLY WHEN SUSTAINED TYPING SPEED STRICTLY EXCEEDS 60 WPM
        heat = getattr(self, 'typing_heat', 0.0)
        is_angry = getattr(self, 'is_angry', False)
        if anim_name == "TYPING" and is_angry and heat > 0.35:
            # Smooth transition to flaming angry red (235, 40, 40)
            t = min(1.0, (heat - 0.35) / 0.50)
            cr = int(custom_r + (235 - custom_r) * t)
            cg = int(custom_g + (40 - custom_g) * t)
            cb = int(custom_b + (40 - custom_b) * t)
            cat_body_color = QColor(cr, cg, cb)
        else:
            cat_body_color = QColor(custom_r, custom_g, custom_b)
            
        MATRIX_COLORS['P'] = cat_body_color
        
        out_r = self.settings.get("matrix_outline_r", 20)
        out_g = self.settings.get("matrix_outline_g", 20)
        out_b = self.settings.get("matrix_outline_b", 20)
        MATRIX_COLORS['S'] = QColor(out_r, out_g, out_b)

        nose_r = self.settings.get("matrix_nose_r", 255)
        nose_g = self.settings.get("matrix_nose_g", 140)
        nose_b = self.settings.get("matrix_nose_b", 165)
        MATRIX_COLORS['N'] = QColor(nose_r, nose_g, nose_b)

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
        painter.drawEllipse(shadow_x, shadow_y, shadow_w, shadow_h)

        # 2. Scruff Pivot Physics & Transforms
        painter.save()

        # Cushioned Landing on Drop: squash and rebound
        cushion_frames = getattr(self, 'landing_cushion_frames', 0)
        if cushion_frames > 0 and anim_name != "DRAGGED":
            if cushion_frames >= 4:
                # Squash phase (frames 6, 5, 4): cat compresses slightly into the floor and widens
                sy = 0.91
                sx = 1.07
            elif cushion_frames >= 2:
                # Rebound phase (frames 3, 2): slight upward bounce
                sy = 1.04
                sx = 0.98
            else:
                # Settle phase (frame 1)
                sy = 1.01
                sx = 0.99
            painter.translate(cx, floor_y)
            painter.scale(sx, sy)
            painter.translate(-cx, -floor_y)

        # Pendulum wobble when dragged
        wobble = getattr(self, 'wobble_angle', 0.0)
        if anim_name == "DRAGGED" and abs(wobble) > 0.05:
            pivot_x = dest_x + dest_width / 2.0
            pivot_y = dest_y + 4.0 * pixel_size # Scruff grab point between ears
            painter.translate(pivot_x, pivot_y)
            painter.rotate(wobble)
            painter.translate(-pivot_x, -pivot_y)

        # 3. Draw Cat Matrix
        painter.setPen(Qt.PenStyle.NoPen)
        coat = self.settings.get("coat_preset", "black")
        if coat == "charcoal":
            coat = "slate"
        active_frame_idx = self.current_frame_index % len(anim_list)
        sheet = self.uses_sheet()
        if sheet:
            dest_x, dest_y = self.draw_sheet(painter, anim_name, cx, floor_y, pixel_size)
        else:
            for r, row_str in enumerate(frame_data):
                logic_r = map_mochi_row(r, stretch_rows_int) if anim_name == "DRAGGED" else r
                for c, char in enumerate(row_str):
                    color = self.get_matrix_pixel_color(coat, anim_name, logic_r, c, char, cat_body_color, custom_r, custom_g, custom_b, active_frame_idx)
                    if color:
                        painter.setBrush(color)
                        px_x = int(dest_x + c * pixel_size)
                        px_y = int(dest_y + r * pixel_size)
                        painter.drawRect(px_x, px_y, pixel_size, pixel_size)

        # 3.5 Draw Equipped Wardrobe Accessory (Ribbon, Hat, Crown)
        # Suppress accessories while typing, listening to music, or stretching
        is_typing_active = (anim_name in ["TYPING", "TYPING_MUSIC"] or getattr(self, 'is_typing', False))
        is_music_active = (anim_name in ["VIBING", "TYPING_MUSIC"] or getattr(self, 'is_listening_to_music', False))
        is_stretching_active = (anim_name == "STRETCHING")
        
        acc_key = self.settings.get("accessory", "none")
        if is_typing_active or is_music_active or is_stretching_active or self.uses_knight():
            acc_key = "none"

        if acc_key in ACCESSORIES and acc_key != "none":
            acc_data = ACCESSORIES[acc_key]
            acc_sprite = acc_data.get("sprite", [])
            acc_colors = acc_data.get("colors", {})
            offsets = acc_data.get("offsets", {})
            
            if anim_name == "DRAGGED":
                off_key = "DRAGGED"
            elif anim_name == "SLEEPING":
                off_key = "SLEEPING"
            else:
                off_key = "IDLE"
                
            off_x, off_y = offsets.get(off_key, offsets.get("IDLE", (0, 0)))
            
            # Breathing & sleeping subtle bob
            if not sheet and anim_name == "SLEEPING" and self.current_frame_index == 1:
                off_y += 1
            elif not sheet and anim_name == "IDLE" and self.current_frame_index in [1, 2]:
                off_y += 1
                
            acc_px_x = int(dest_x + off_x * pixel_size)
            acc_px_y = int(dest_y + off_y * pixel_size)
            
            painter.setPen(Qt.PenStyle.NoPen)
            for sy, sline in enumerate(acc_sprite):
                for sx, sch in enumerate(sline):
                    if sch in acc_colors:
                        painter.setBrush(acc_colors[sch])
                        painter.drawRect(
                            acc_px_x + sx * pixel_size,
                            acc_px_y + sy * pixel_size,
                            pixel_size,
                            pixel_size
                        )

        # Rising heat steam vapors when cat is angry or hot from typing (matching Image 5 reference)
        if (is_angry or heat > 0.40) and anim_name == "TYPING" and not self.uses_knight():
            steam_offsets = [-7, 0, 7]
            head_cx = dest_x + int(18 * pixel_size)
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
            font = QFont("Segoe UI", 11, QFont.Weight.Bold)
            font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
            painter.setFont(font)
            head_x = dest_x + int(13.5 * pixel_size)
            head_y = dest_y + int(4 * pixel_size)
            for n in self.music_notes:
                alpha = int(max(0, min(255, n[2])))
                col = QColor(n[5])
                col.setAlpha(alpha)
                painter.setPen(col)
                nx = int(head_x + n[0] * pixel_size * 0.45)
                ny = int(head_y + n[1] * pixel_size * 0.45)
                painter.drawText(nx, ny, n[4])

        # 5. Eye Rendering (Active Real-time Mouse Eye Follow for IDLE & TYPING)
        # Eye tracking is active in BOTH IDLE and TYPING (and VIBING/WATCHING)!
        has_dynamic_eyes = (anim_name in ["IDLE", "TYPING", "VIBING", "WATCHING"])
        
        if not sheet and getattr(self, 'is_blinking', False) and anim_name != "DRAGGED":
            # Natural blinking: clean sleeping slit _ _ across row 10 (IDLE) or row 13 (TYPING)
            ps = pixel_size
            painter.setPen(Qt.PenStyle.NoPen)
            if anim_name == "TYPING":
                # Cover typing eyes with body color and draw clean horizontal slits
                painter.setBrush(cat_body_color)
                painter.drawRect(int(dest_x + 11 * ps), int(dest_y + 11 * ps), int(5 * ps), int(5 * ps))
                painter.drawRect(int(dest_x + 20 * ps), int(dest_y + 11 * ps), int(5 * ps), int(5 * ps))
                painter.setBrush(QColor(255, 255, 255))
                painter.drawRect(int(dest_x + 11 * ps), int(dest_y + 13 * ps), int(5 * ps), ps)
                painter.drawRect(int(dest_x + 20 * ps), int(dest_y + 13 * ps), int(5 * ps), ps)
            else:
                # Cover idle eyes with body color and draw clean horizontal slits
                painter.setBrush(cat_body_color)
                painter.drawRect(int(dest_x + 6 * ps), int(dest_y + 8 * ps), int(5 * ps), int(5 * ps))
                painter.drawRect(int(dest_x + 17 * ps), int(dest_y + 8 * ps), int(5 * ps), int(5 * ps))
                painter.setBrush(QColor(255, 255, 255))
                painter.drawRect(int(dest_x + 6 * ps), int(dest_y + 10 * ps), int(5 * ps), ps)
                painter.drawRect(int(dest_x + 17 * ps), int(dest_y + 10 * ps), int(5 * ps), ps)

        elif not sheet and has_dynamic_eyes:
            # Active Real-time Mouse Eye Follow for BOTH eyes (works in IDLE AND TYPING)!
            mouse_pos = QCursor.pos()
            cat_global = self.mapToGlobal(QPoint(int(cx), int(cy)))
            dx = mouse_pos.x() - cat_global.x()
            dy = mouse_pos.y() - cat_global.y()
            dist = math.hypot(dx, dy)
            
            # Gaze offset inside the 3x3 eye socket (-1, 0, or +1 pixel):
            if dist > 25:
                gaze_x = int(round(max(-1.0, min(1.0, dx / (dist * 0.7)))))
                gaze_y = int(round(max(-1.0, min(1.0, dy / (dist * 0.7)))))
            else:
                gaze_x = 0
                gaze_y = 0
                

                
            ps = pixel_size
            painter.setBrush(QColor(255, 255, 255))
            painter.setPen(Qt.PenStyle.NoPen)
            
            if anim_name == "TYPING":
                # In TYPING, eyes are centered at col 13 and col 22, row 13
                lx = int(dest_x + (13 + gaze_x) * ps)
                ly = int(dest_y + (13 + gaze_y) * ps)
                painter.drawRect(lx, ly, ps, ps)
                
                rx = int(dest_x + (22 + gaze_x) * ps)
                ry = int(dest_y + (13 + gaze_y) * ps)
                painter.drawRect(rx, ry, ps, ps)
            else:
                # In IDLE_32 (and WATCHING, VIBING), eyes are centered at col 8 and col 19, row 10
                lx = int(dest_x + (8 + gaze_x) * ps)
                ly = int(dest_y + (10 + gaze_y) * ps)
                painter.drawRect(lx, ly, ps, ps)
                
                rx = int(dest_x + (19 + gaze_x) * ps)
                ry = int(dest_y + (10 + gaze_y) * ps)
                painter.drawRect(rx, ry, ps, ps)


        # Restore coordinate space for speech bubble and HUD
        painter.restore()

        # 6. Speech Bubble / Reminders / Pomodoro / Now Playing
        self.bubble_interactive_rect = QRect()
        msg_to_draw = None
        if hasattr(self, 'track_bubble_message') and self.track_bubble_message:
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
                hy = int(cy + h[1])
                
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
                    self.track_bubble_message = None
                    self.pinned_message = ""
                    if hasattr(self, '_track_bubble_timer') and self._track_bubble_timer:
                        self._track_bubble_timer.stop()
                    self.bubble_interactive_rect = QRect()
                    self.update()
                    return  # Dismiss immediately without waiting for timeout, consume click

            if self.state == "SLEEPING":
                self.wake_up()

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
                self.state = "IDLE"
                self.idle_time = 0
                self.landing_cushion_frames = 6  # ~120ms squash-and-rebound cushion upon landing
            else:
                if self.state != "WAKING":
                    # Petting / Purring on click!
                    self.state = "PURRING"
                    self.is_petting = True
                    self.idle_time = 0
                    self.hearts.append([random.randint(-8, 8), random.randint(-28, -16), 255.0, random.uniform(0.8, 1.4)])
                    self._purr_timer.start(3000)
            self.update()

    def reset_to_idle(self):
        self.is_petting = False
        if self.state == "PURRING":
            self.state = "IDLE"
        self.update()

if __name__ == '__main__':
    import traceback
    def excepthook(exc_type, exc_value, exc_tb):
        log_path = os.path.join(APP_DIR, "error.log")
        with open(log_path, "w", encoding="utf-8") as f:
            traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
    sys.excepthook = excepthook

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pet = PetWidget()
    app.aboutToQuit.connect(pet.cleanup)
    pet.show()
    sys.exit(app.exec())

