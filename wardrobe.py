"""Native pixel accessories, character palettes and local outfit snapshots."""
from array import array
from functools import lru_cache

from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QImage, QPainter, QPixmap
from PyQt6.QtWidgets import (QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMenu,
                             QPushButton, QVBoxLayout, QWidget)


ACCESSORIES = {
    "none": {
        "name": "None",
        "icon": "❌",
        "desc": "No headwear",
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


# S, M, L are the shade, midtone and highlight of the selected fabric.
ACCENTS = {
    "classic": ("Classic", "8f344f ed667b ffb49c"),
    "mint": ("Mint", "196b68 48d6b1 b7ffdc"),
    "sky": ("Sky", "27548e 52acf5 bfeaff"),
    "lilac": ("Lilac", "623c98 ab7ff1 e6c6ff"),
    "honey": ("Honey", "b46122 ffaf32 fff099"),
    "rose": ("Rose", "a43471 fe78aa ffd1df"),
}


def item(name, desc, rows, accent="classic", **details):
    colors = {"#": QColor("#251d35"), "W": QColor("#fff5dc"), "Y": QColor("#ffbf3e")}
    colors.update(zip("SML", (QColor("#"+c) for c in ACCENTS[accent][1].split())))
    colors.update({key: QColor("#"+value) for key, value in details.items()})
    return dict(name=name, desc=desc, sprite=rows, colors=colors, accent=accent)


ACCESSORIES.update(
    beret=item("Beret", "Slouchy beret with a brass pin", [
        ".......##.......",
        "......#MM#......",
        "....###SS####...",
        "..##LLLLMMMMM#..",
        ".#LLMMMMMMMMMS#.",
        "#LMMMMMMMMYMMMS#",
        "#MMMMMMMMMYMMSS#",
        ".#SSSSSSSSSSS##.",
        "..#SSSSSSSSS#...",
        "...#########....",
    ]),
    sprout=item("Sprout", "A tiny pair of unfurling leaves", [
        "..........####.",
        ".####...##LLLM#",
        "#LLMM##.#LMMMS#",
        "#LMMMMS#MMMSS#.",
        ".#MMSSM#MSS##..",
        "..####M#M##....",
        "......#M#......",
        "......#S#......",
        ".....##S##.....",
    ], "mint"),
    frog=item("Frog cap", "A smiling frog with rosy cheeks", [
        "..####....####..",
        ".#LLLL#..#LLLL#.",
        ".#LWWM####MWWL#.",
        ".#LW#MLLLLM#WL#.",
        ".#MMMMMMMMMMMM#.",
        "#LMMMMMMMMMMMMM#",
        "#MMRRMM##MMRRMM#",
        "#MMMMMMMMMMMMMS#",
        ".#SSSSSSSSSSSS#.",
        "..############..",
    ], "mint", R="ff9188"),
    bloom=item("Blossom", "A flower and two leaves tucked beside one ear", [
        "...###.....",
        "..#LLM#.##.",
        "###LMM##GG#",
        "#LLMYYMGGG#",
        "#LMMYYMM##.",
        ".#MMLMMLS#.",
        "#GG#LMMS#..",
        "#G#.####...",
        ".#.........",
    ], "rose", G="71cd93"),
)

NECK = {
    "none": item("None", "No neckwear", []),
    "bow": item("Bow tie", "Folded satin bow", [
        ".###.....###.",
        "#LLM##.##MLL#",
        "#LMMS###SMML#",
        "#MMS#LMM#SMM#",
        "#MMS#MSS#SMM#",
        "#SSMM###MMSS#",
        ".####...####.",
    ]),
    "bell": item("Bell", "A golden bell on a woven collar", [
        "##...........##",
        "#M###########M#",
        ".#MLLLLLLLLLM#.",
        "..#SS#####SS#..",
        "...##WWYYY##...",
        "....#YYYYY#....",
        "....#YY#YY#....",
        ".....#####.....",
    ], "sky"),
    "scarf": item("Scarf", "Striped scarf with a fringed end", [
        ".##############.",
        "#LLLLMMMMMMMMMS#",
        "#MMMMMMMMMSSSSS#",
        ".#SSSSSSS#MLM##.",
        "..########MLM#..",
        ".........#MLM#..",
        ".........#WWW#..",
        ".........#MMM#..",
        "..........#.#...",
    ], "lilac"),
    "bandana": item("Bandana", "Folded kerchief with a diamond motif", [
        "###############",
        "#LLLMMMMMMMMMS#",
        ".#MMMMMWMMMMS#.",
        "..#MMMWWWMMM#..",
        "...#MMMWMMS#...",
        "....#MMMSS#....",
        ".....#MSS#.....",
        "......###......",
    ], "mint"),
}

# Only replace the original coat ramps. Outlines, pupils, pads and props
# retain their source colors, including Billy's moving lens highlights.
COATS = {
    "nyx": {
        "original": ("Onyx", "0f0f14 19191f 24242e 31313c 454450 555360"),
        "dusk": ("Dusk", "19162c 28203d 3c3057 534572 756297 9986b9"),
        "mist": ("Mist", "242a3b 353e55 515f79 697e96 93a7c0 c3d6dc"),
        "mocha": ("Mocha", "25171b 39252a 513438 754843 986556 c88c70"),
    },
    "billy": {
        "original": ("Ginger", "f6b455 ffcf7b d89039 d56125 f08832 b64921"),
        "cream": ("Cream", "ffe0ac fff3d6 e8b97b cc874f f5b574 a75634"),
        "peach": ("Peach", "ffa487 ffc2a8 d97464 b84958 ec6a69 943948"),
        "frost": ("Frost", "acc9ed e2f4ff 7d99c4 546ea4 7293c1 394d79"),
    },
}
ORIGINAL = dict(hat="none", neck="none", accent="classic", coat="original")


def profiles(settings):
    stored = settings.get("outfits")
    result = {}
    for cat in COATS:
        choices = dict(hat=ACCESSORIES, neck=NECK, accent=ACCENTS, coat=COATS[cat])

        def clean(data):
            if not isinstance(data, dict):
                return None
            return {key: data[key] if isinstance(data.get(key), str) and data[key] in options
                    else ORIGINAL[key] for key, options in choices.items()}

        record = stored.get(cat) if isinstance(stored, dict) else None
        if not isinstance(record, dict):
            record = {}
        current = clean(record.get("current")) or clean({"hat": settings.get("accessory")})
        slots = record.get("slots")
        slots = slots[:3] if isinstance(slots, list) else []
        result[cat] = {"current": current, "slots": [clean(s) for s in slots]+[None]*(3-len(slots))}
    return result


@lru_cache(maxsize=8)
def ramp(cat, coat):
    def values(key):
        return [0xff000000 | int(rgb, 16) for rgb in COATS[cat][key][1].split()]
    return dict(zip(values("original"), values(coat)))


def recolor(frame, cat, coat):
    if coat == "original":
        return frame
    image = frame.toImage().convertToFormat(QImage.Format.Format_ARGB32)
    pixels = image.bits().asarray(image.sizeInBytes())
    words = memoryview(pixels).cast("I")
    get = ramp(cat, coat).get
    words[:] = array("I", (get(px, px) for px in words))
    return QPixmap.fromImage(image)


@lru_cache(maxsize=96)
def sprite(kind, key, accent):
    info = (ACCESSORIES if kind == "hat" else NECK)[key]
    rows = info["sprite"]
    colors = info["colors"].copy()
    fabric = info.get("accent", "classic") if accent == "classic" else accent
    shade, mid, light = [QColor("#"+c) for c in ACCENTS[fabric][1].split()]
    if "accent" in info:
        colors.update(S=shade, M=mid, L=light)
    elif accent != "classic":
        if key == "crown":
            colors.update(T=mid)
        elif key == "wizard":
            colors.update(S=shade, P=mid, L=light)
        elif key == "party":
            colors.update(D=shade, P=mid, G=light)
    result = QPixmap(len(rows[0]), len(rows))
    result.fill(Qt.GlobalColor.transparent)
    p = QPainter(result)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                p.fillRect(x, y, 1, 1, colors[ch])
    p.end()
    return result


def dress(painter, look, cat, hx, hy, scale, pose, frame=0):
    """Place on whole device pixels from the animated head's top center."""
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
    billy = cat == "billy"
    neck = look["neck"]
    if neck != "none" and pose not in ("SLEEPING", "SETTLE", "DREAM", "STRETCHING",
                                       "LOAF", "GROOM", "YAWN"):
        piece = sprite("neck", neck, look["accent"])
        unit = scale*(.94 if billy else .84)
        w, h = round(piece.width()*unit), round(piece.height()*unit)
        depth = 14 if billy else 15.5
        if pose == "CHIN":
            depth += min(1, frame/5, (23-frame)/5)*2
        y = hy+round(depth*scale)
        painter.drawPixmap(QRect(hx-w//2, y, w, h), piece)
    hat = look["hat"]
    if hat == "none" or pose in ("TYPING", "TYPING_MUSIC", "KEYS_OUT", "VIBING", "STRETCHING"):
        return
    piece = sprite("hat", hat, look["accent"])
    unit = scale*(1 if cat == "particles" else .75)
    w, h = round(piece.width()*unit), round(piece.height()*unit)
    x = hx + (round(5*scale) if hat == "bloom" else 0)
    y = hy + round((5 if cat == "particles" else 4)*scale)
    if pose == "BOOP" and billy:
        # Make space for the glasses springing up.
        y -= round(2.5*scale*max(0, min(1, frame/5, (14-frame)/6)))
    if pose == "TILT":
        # Follow the same eased integer slope as the sprite generators.
        t = min(1, frame/8, (23-frame)/8)
        slope = round(3*t*t*(3-2*t)) * (-1 if billy else 1)
        x += round(slope*scale*.45)
        for col in range(piece.width()):
            left = x-w//2 + round(col*unit)
            right = x-w//2 + round((col+1)*unit)
            offset = round(slope*((left+right)/2-hx)/(15 if billy else 14))
            painter.drawPixmap(QRect(left, y-h+offset, right-left, h), piece,
                               QRect(col, 0, 1, piece.height()))
    else:
        painter.drawPixmap(QRect(x-w//2, y-h, w, h), piece)


def swatch(colors):
    tile = QPixmap(24, 16)
    tile.fill(Qt.GlobalColor.transparent)
    p = QPainter(tile)
    for index, color in enumerate(colors):
        p.fillRect(2+index*7, 1, 7, 14, QColor("#"+color))
    p.end()
    return QIcon(tile)


def icon(kind, key, accent):
    if key != "none":
        return QIcon(sprite(kind, key, accent).scaled(
            32, 28, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation))
    tile = QPixmap(20, 20)
    tile.fill(Qt.GlobalColor.transparent)
    p = QPainter(tile)
    p.setPen(QColor("#c1c0df"))
    p.drawEllipse(2, 2, 16, 16)
    p.drawLine(4, 16, 16, 4)
    p.end()
    return QIcon(tile)


class WardrobePanel(QWidget):
    def __init__(self, pet, refresh):
        super().__init__()
        self.pet = pet
        self.refresh = refresh
        self.setStyleSheet("QPushButton {padding: 5px 3px; font-size: 12px;} "
                           "QPushButton:focus {padding: 4px 2px;}")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(9)
        self.options = {}
        self.hats = QGroupBox()
        layout.addWidget(self.hats)
        self.neck = QGroupBox("Neckwear")
        layout.addWidget(self.neck)
        self.colors = QGroupBox("Colors")
        layout.addWidget(self.colors)
        self.looks = QGroupBox("Saved looks")
        layout.addWidget(self.looks)
        self.hint = QLabel()
        self.hint.setObjectName("hint")
        self.hint.setWordWrap(True)
        layout.addWidget(self.hint)
        layout.addStretch()

        def choice(group, kind, labels, columns):
            grid = QGridLayout(group) if isinstance(group, QGroupBox) else group
            buttons = {}
            for i, (key, label) in enumerate(labels.items()):
                btn = QPushButton(label)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setCheckable(True)
                btn.setMinimumHeight(42)
                btn.setIconSize(QSize(32, 28))
                btn.clicked.connect(lambda _, k=key: self.choose(kind, k))
                grid.addWidget(btn, i//columns, i%columns)
                grid.setColumnStretch(i%columns, 1)
                buttons[key] = btn
            self.options[kind] = buttons

        choice(self.hats, "hat", {key: value["name"].replace("Golden ", "").replace(" Hat", "")
                                  for key, value in ACCESSORIES.items()}, 4)
        choice(self.neck, "neck", {key: info["name"] for key, info in NECK.items()}, 5)
        for kind, items in (("hat", ACCESSORIES), ("neck", NECK)):
            for key, button in self.options[kind].items():
                button.setToolTip(items[key]["desc"])
                button.setAccessibleName(kind.title()+" · "+items[key]["name"])

        rows = QVBoxLayout(self.colors)
        for kind, title, keys in (("coat", "Coat", range(4)), ("accent", "Accent", ACCENTS)):
            line = QHBoxLayout()
            rows.addLayout(line)
            caption = QLabel(title)
            caption.setFixedWidth(52)
            line.addWidget(caption)
            buttons = {}
            for key in keys:
                button = QPushButton()
                button.setCheckable(True)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setIconSize(QSize(24, 16))
                button.clicked.connect(lambda _, k=key, field=kind: self.choose(field, k))
                buttons[key] = button
                line.addWidget(button, 1)
            self.options[kind] = buttons

        line = QHBoxLayout(self.looks)
        self.slots = []
        self.save = QPushButton("Save to")
        menu = QMenu(self.save)
        menu.setStyleSheet("QMenu {background:#202031; padding:5px;} "
                           "QMenu::item {padding:7px 14px;} QMenu::item:selected {background:#453866;}")
        self.save.setMenu(menu)
        self.save_actions = []
        for i in range(3):
            button = QPushButton()
            button.clicked.connect(lambda _, n=i: self.slot(n))
            line.addWidget(button, 1)
            self.slots.append(button)
            self.save_actions.append(menu.addAction(f"Look {i+1}", lambda n=i: self.slot(n, True)))
        menu.addSeparator()
        self.clear_actions = [menu.addAction(f"Clear Look {i+1}", lambda n=i: self.clear_slot(n))
                              for i in range(3)]
        line.addWidget(self.save, 1)
        self.reset = QPushButton("Original")
        self.reset.setToolTip("Restore the original coat and remove accessories. Saved looks stay available.")
        self.reset.clicked.connect(self.restore)
        line.addWidget(self.reset, 1)
        self.sync()

    def choose(self, field, key):
        if self.pet.uses_sheet():
            if field == "coat":
                key = list(COATS[self.pet.character])[key]
            self.pet.outfit[field] = key
        elif field == "hat":
            self.pet.settings["accessory"] = key
        self.apply()

    def slot(self, index, replace=False):
        if not self.pet.uses_sheet():
            return
        slots = self.pet.settings["outfits"][self.pet.character]["slots"]
        if replace or slots[index] is None:
            slots[index] = self.pet.outfit.copy()
        else:
            self.pet.outfit.update(slots[index])
        self.apply()

    def clear_slot(self, index):
        self.pet.settings["outfits"][self.pet.character]["slots"][index] = None
        self.apply()

    def restore(self):
        self.pet.outfit.update(ORIGINAL)
        self.apply()

    def apply(self):
        self.sync()
        self.refresh()
        self.pet.save_and_apply_settings()
        self.pet.update()

    def sync(self):
        sheet = self.pet.uses_sheet()
        look = self.pet.outfit
        for group in (self.neck, self.colors, self.looks):
            group.setVisible(sheet)
            group.setEnabled(sheet)
        self.hats.setTitle(self.pet.character.title()+" · Headwear" if sheet else "Particle Generator · Headwear")
        for kind in ("hat", "neck"):
            for key, button in self.options[kind].items():
                button.setChecked(key == look[kind])
                button.setIcon(icon(kind, key, look["accent"]))
        if not sheet:
            self.hint.setText("Switch to Sprite Sheet in Appearance for neckwear, colors and saved looks.")
            return
        for kind, choices in (("coat", COATS[self.pet.character]), ("accent", ACCENTS)):
            for (key, (name, ramp_text)), btn in zip(choices.items(), self.options[kind].values()):
                colors = ramp_text.split()
                if kind == "coat":
                    colors = colors[2:5] if self.pet.character == "nyx" else colors[2::-1]
                    btn.setText(name)
                btn.setIcon(swatch(colors))
                btn.setChecked(key == look[kind])
                btn.setAccessibleName(kind.title()+" · "+name)
                btn.setToolTip(name if key != "classic" else "Original accessory colors")
        slots = self.pet.settings["outfits"][self.pet.character]["slots"]
        for i, snapshot in enumerate(slots):
            button = self.slots[i]
            title = f"Look {i+1}"
            self.clear_actions[i].setEnabled(snapshot is not None)
            button.setText(title if snapshot else f"+ Save {i+1}")
            self.save_actions[i].setText(("Replace " if snapshot else "Save ")+title)
            if snapshot:
                parts = (COATS[self.pet.character][snapshot["coat"]][0],
                         ACCESSORIES[snapshot["hat"]]["name"], NECK[snapshot["neck"]]["name"],
                         ACCENTS[snapshot["accent"]][0])
                button.setToolTip(" · ".join(parts))
                kind = "hat" if snapshot["hat"] != "none" else "neck"
                button.setIcon(icon(kind, snapshot[kind], snapshot["accent"]))
            else:
                button.setIcon(QIcon())
                button.setToolTip("Save the current outfit here")
            button.setAccessibleDescription(button.toolTip())
        self.hint.setText("Hats come off for typing, music and stretches. Saved looks are per cat.")
