"""Render the README outfit gallery with the desktop wardrobe renderer."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from PyQt6.QtCore import QRect
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
from wardrobe import dress, recolor
from settings_scene import landscape
import json


LOOKS = {
    "nyx": [
        ("frog", "bell", "mint", "original"),
        ("wizard", "scarf", "lilac", "dusk"),
        ("bloom", "bow", "rose", "mist"),
        ("sprout", "bandana", "classic", "mocha"),
    ],
    "billy": [
        ("beret", "bow", "classic", "original"),
        ("crown", "bell", "sky", "cream"),
        ("party", "bandana", "classic", "peach"),
        ("frog", "scarf", "sky", "frost"),
    ],
}


def gallery():
    canvas = QPixmap(704, 404)
    canvas.fill(QColor("#232239"))
    p = QPainter(canvas)
    for j, (cat, outfits) in enumerate(LOOKS.items()):
        idle = json.loads((ROOT / f"{cat}.json").read_text(encoding="utf8"))["animations"]["IDLE"]
        hx, hy = idle["head"][0]
        frame = QPixmap(str(ROOT / f"{cat}.png")).copy(0, 80*idle["row"], 80, 80)
        for i, (hat, neck, accent, coat) in enumerate(outfits):
            x, y = i*176, j*202
            sky = ("#b4d9d3", "#c5bedf", "#edc8d1", "#bdcfea")[i]
            p.fillRect(x+4, y+4, 168, 194, QColor(sky))
            for sx, sy in ((24, 57), (137, 34), (144, 96)):
                p.fillRect(x+sx, y+sy-3, 2, 8, QColor("#fff6db"))
                p.fillRect(x+sx-3, y+sy, 8, 2, QColor("#fff6db"))
            p.fillRect(x+4, y+177, 168, 21, QColor("#978eaf"))
            p.fillRect(x+4, y+177, 168, 3, QColor("#fff2d9"))
            p.fillRect(x+33, y+177, 98, 5, QColor("#625779"))
            p.drawPixmap(QRect(x+8, y+25, 160, 160), recolor(frame, cat, coat))
            dress(p, dict(hat=hat, neck=neck, accent=accent), cat, x+8+2*hx, y+25+2*hy, 4, "IDLE")
    p.end()
    return canvas


def banner():
    """Draw the project wordmark in the same scene as the Wardrobe tab."""
    scene = landscape(920, 506).copy(0, 0, 920, 396)
    p = QPainter(scene)
    letters = [
        ["##....##", "###...##", "####..##", "#####.##", "##.#####", "##..####", "##...###", "##....##"],
        ["##....##", "##....##", ".##..##.", "..####..", "...##...", "...##...", "...##...", "...##..."],
        ["##....##", "###..###", ".######.", "..####..", "..####..", ".######.", "###..###", "##....##"],
    ]
    for margin, drop, ink in ((8, 9, "#272043"), (8, 0, "#272043"), (0, 8, "#da7398"), (0, 0, "#fff3cd")):
        for n, glyph in enumerate(letters):
            for y, line in enumerate(glyph):
                for x, cell in enumerate(line):
                    if cell == "#":
                        p.fillRect(292+n*120+x*12-margin, 96+y*12+drop-margin,
                                   12+2*margin, 12+2*margin, QColor(ink))
    font = QFont("Consolas")
    font.setBold(True)
    font.setPixelSize(19)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3)
    p.setFont(font)
    p.fillRect(313, 225, 294, 38, QColor("#272043"))
    p.setPen(QColor("#b7ffe0"))
    p.drawText(QRect(313, 224, 294, 38), Qt.AlignmentFlag.AlignCenter, "DESKTOP COMPANION")
    for cat, x, hat, neck, accent in (("nyx", 55, "frog", "bell", "mint"),
                                      ("billy", 630, "beret", "bow", "classic")):
        idle = json.loads((ROOT / f"{cat}.json").read_text(encoding="utf8"))["animations"]["IDLE"]
        hx, hy = idle["head"][0]
        source = QPixmap(str(ROOT / f"{cat}.png"))
        p.drawPixmap(QRect(x, 134, 240, 240), source, QRect(0, idle["row"]*80, 80, 80))
        dress(p, dict(hat=hat, neck=neck, accent=accent), cat, x+3*hx, 134+3*hy, 6, "IDLE")
    for x, y in ((80, 169), (813, 152), (446, 42)):
        for j, row in enumerate((".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")):
            for i, cell in enumerate(row):
                if cell == "#":
                    p.fillRect(x+4*i, y+4*j, 4, 4, QColor("#fff1cc" if (i, j) == (1, 1) else "#ff91ab"))
    p.end()
    return scene


if __name__ == "__main__":
    qt = QApplication([])
    if not gallery().save(str(ROOT / "wardrobe.png")):
        raise OSError("Could not save wardrobe preview")
    if not banner().save(str(ROOT / "banner.png")):
        raise OSError("Could not save README banner")
