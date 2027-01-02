"""Moonlit pixel landscape for the settings window."""
import math
import random
from wardrobe import dress
from functools import lru_cache

from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPixmap


@lru_cache(maxsize=1)
def landscape(w, h):
    rng = random.Random(41)
    canvas = QPixmap(w, h)
    canvas.fill(Qt.GlobalColor.transparent)
    p = QPainter(canvas)
    path = QPainterPath()
    path.addRoundedRect(0, 0, w, h, 18, 18)
    p.setClipPath(path)
    sky = QLinearGradient(0, 0, 0, h)
    for y, color in [(0, "#25234e"), (.37, "#7058ac"), (.57, "#efa0ad"),
                     (.67, "#8279c7"), (1, "#25243f")]:
        sky.setColorAt(y, QColor(color))
    p.fillRect(canvas.rect(), sky)
    def block(x, y, width, height, color):
        p.fillRect(x, y, width, height, QColor(color))

    for i in range(52):
        x, y = rng.randrange(5, w-5), rng.randrange(14, h//2)
        block(x, y, 2, 2, "#ecdbfb")
        if i % 9 == 0:
            block(x-2, y, 6, 2, "#ffe5b4")
            block(x, y-2, 2, 6, "#ffe5b4")
    for j in range(-8, 9):
        r = round(math.sqrt(72-j*j))
        cut = round(math.sqrt(max(0, 56-(j+3)**2)))
        block(186-3*r, 88+j*3, 3*min(2*r, r+4-cut), 3, "#fff0c8")
    horizon = int(.57*h)
    for y, color in [(horizon-95, "#ecaccd"), (horizon-61, "#ffcabd")]:
        for x in (-25, 170):
            for j in range(4):
                block(x+j*9, y-j*4, 105-j*28, 4, color)
    for layer, color in enumerate(("#845e9f", "#574985", "#393967")):
        for x in range(0, w, 5):
            y = 12 + (2-layer)*14 + round(15*math.sin(x/34+layer*3)+9*math.sin(x/16+layer))
            block(x, horizon-y, 5, y+6, color)
    for i in range(46):
        block(rng.randrange(w), horizon+rng.randrange(6, 63), rng.randrange(5, 37), 2, "#fbc8bd")
    floor = h-144
    for side in (0, 1):
        for i in range(6):
            x = (w if side else 0) + (1 if not side else -1)*i*11
            height = 145-i*17+rng.randrange(20)
            for j in range(height//5):
                r = 2+(j//3+j%4)*2
                block(x-r, floor-height+5*j, 2*r, 6, "#27294d")
    block(0, floor, w, 144, "#202039")
    block(0, floor, w, 4, "#9786ce")
    for i in range(65):
        block(rng.randrange(w), floor+rng.randrange(3, 24), rng.randrange(3, 14), 3, "#423966")
    p.end()
    return canvas


def preview_scene(pet, size, name, caption, fitting=False):
    w, h = size.width(), size.height()
    result = landscape(w, h).copy()
    p = QPainter(result)
    ps = max(2, int(pet.scale_factor))
    if fitting:
        # A stable try-on pose keeps hats visible even during music or sleep.
        x, y = w//2-80, h-144-152
        p.drawPixmap(QRect(x, y, 160, 160), pet.sheet_frame("IDLE", 0, 4))
        hx, hy = pet.atlas[1]["animations"]["IDLE"]["head"][0]
        dress(p, pet.outfit, pet.character, x+2*hx, y+2*hy, 4, "IDLE")
        caption = "Wardrobe"
    else:
        frame = pet.grab(QRect(pet.width()//2-112, pet.height()//2+16*ps-212, 224, 222))
        p.drawPixmap((w-224)//2, h-356, frame)
    for text, y, points, color in [("N Y X", 19, 12, "#f2eaff"), (name, h-109, 20, "#ffffff"),
                                   (caption, h-68, 11, "#c1bfdf")]:
        font = QFont("Segoe UI", points)
        font.setBold(text != caption)
        p.setFont(font)
        p.setPen(QColor(color))
        p.drawText(QRect(0, y, w, 38), Qt.AlignmentFlag.AlignCenter, text)
    p.end()
    return result
