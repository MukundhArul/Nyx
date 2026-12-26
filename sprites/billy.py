"""Bake Billy's 12 animations from a grid of miniature keycaps. Requires Pillow."""
import base64
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
TIMES = dict(IDLE=135, PURRING=90, TYPING=65, SLEEPING=200, VIBING=85,
             WATCHING=155, DRAGGED=80, STRETCHING=100, TYPING_MUSIC=65,
             GROOM=95, YAWN=120, WAVE=90)
# Face, top reflection and recessed lower edge.
PALETTE = {
    "#": ("#121119", "#34313b", "#06050d"),
    "o": ("#f6b455", "#ffcf7b", "#d89039"),
    "r": ("#d56125", "#f08832", "#b64921"),
    "p": ("#fc8f76", "#ffcda1", "#ce574d"),
    "w": ("#ffedd1", "#fff9ec", "#ebba88"),
    "v": ("#6951af", "#a897ff", "#45376c"),
    "a": ("#4acfd9", "#c3ffff", "#3689ae"),
    "k": ("#716a87", "#bab4d1", "#474263"),
}


def key(draw, x, y, color):
    face, light, shadow = PALETTE[color]
    draw.rectangle((x, y, x+2, y+2), fill=face)
    draw.point((x+1, y), fill=light)
    draw.point((x+2, y+1), fill=shadow)
    draw.line((x, y+2, x+2, y+2), fill=shadow)


def glasses(direction, watching):
    image = Image.new("RGBA", (34, 9))
    d = ImageDraw.Draw(image)
    for row, line in enumerate(("###########", ".####.####.", ".###...###.")):
        for i, cell in enumerate(line):
            if cell == "#":
                key(d, i*3+1, row*3, "#")
    dx, dy = direction % 3 - 1, direction // 3 - 1
    for x in (9, 25):
        x += dx*2
        y = 4 + dy*2
        d.line((x-1, y+1, x+1, y-1), fill="#79e7ff" if watching else "#b7adbd")
        d.point((x+1, y-1), fill="#ffffff")
        d.point((x+2, y+1), fill="#585677")
    return image


def encode(image):
    stream = io.BytesIO()
    image.save(stream, "PNG")
    return base64.b64encode(stream.getvalue()).decode()


def frame(name, i):
    image = Image.new("RGBA", (80, 80))
    d = ImageDraw.Draw(image)
    t = math.tau * i / 12
    pulse = (1 - math.cos(t)) / 2
    sleep = name == "SLEEPING"
    music = name in ("VIBING", "TYPING_MUSIC")
    typing = name.startswith("TYPING")
    wave = name == "WAVE"
    groom = name == "GROOM"
    drag = name == "DRAGGED"
    stretch = name == "STRETCHING"
    purr = name == "PURRING"
    yawn = name == "YAWN"
    raised = round(5*pulse) if stretch else 0
    swing = round(3*math.sin(t)) if drag else 0
    hx = 33 + (round(3*math.sin(t)) if music else 0)
    if groom:
        hx -= round(3*pulse)
    hy = 10 + round(2*pulse) - raised
    if sleep:
        hy = 31 + round(2*pulse)
    elif music:
        hy = 10 + round(2*math.cos(2*t))
    elif purr:
        hy = 11 + round(math.sin(2*t))
    elif yawn:
        hy -= round(4*pulse)
    elif drag:
        hy = 6
    elif groom:
        hy += round(4*pulse)
    elif name == "WATCHING":
        hx += round(2*math.sin(t))
        hy -= 1

    def head(x, y, color):
        key(d, hx-1+3*x, hy+3*y, color)

    def body(x, y, color):
        key(d, 32+3*x+swing, 10+3*y, color)

    # Jointed tail. Stroke the outside before laying down the orange center.
    curl = round((1 if sleep else 2)*math.sin(t))
    tail = [(x, 19) for x in range(6, 12)]
    for n in range(1, 7 if not sleep else 4):
        tail.append((11 + round(curl*(n/6)**2), 19-n))
    tail.append((min(13, tail[-1][0]+1), tail[-1][1]))
    for x, y in tail:
        for ox, oy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            body(x+ox, y+oy, "#")
    for x, y in tail:
        body(x, y, "r" if y in (15, 18) else "o")

    # One rounded silhouette, including the ears and the striped hips.
    widths = (6, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 7, 6)
    for y, width in enumerate(widths, 7):
        if sleep and y < 15:
            continue
        if stretch and 10 <= y <= 16:
            width -= round(pulse)
        if drag:
            width -= 1
        for x in range(-width, width+1):
            col = "o"
            if abs(x) == width or y == 20:
                col = "#"
            elif (y in (13, 16) and abs(x) >= width-2) or (y in (14, 17) and abs(x) == width-1):
                col = "r"
            body(x, y, col)
    for side in (-1, 1):
        for y in range(17 if not sleep else 19, 22):
            for n in (-1, 0, 1):
                body(3*side+n, y, "#" if n or y == 21 else "o")

    # Extend the shoulders to the moving head, keeping a solid belly.
    for y in range(hy+21, 43, 3):
        if sleep:
            break
        a = (y-hy-20)/max(1, 43-hy-20)
        center = round(hx*(1-a)+(33+swing)*a)
        width = 7 if y >= hy+24 else 6
        for x in range(-width, width+1):
            key(d, center-1+3*x, y, "#" if abs(x) == width else "o")
    for y, line in enumerate((
        "..#.....#..",
        ".#o#...#o#.",
        ".#or###ro#.",
        "#oorororoo#",
        "#ooooooooo#",
        "ooooooooooo",
        "ooooooooooo",
        "ooooo#ooooo",
        "oooo#o#oooo",
    )):
        for x, col in enumerate(line, -5):
            if col != ".":
                head(x, y, col)
    for side in (-1, 1):
        for row in (5, 6, 7):
            head(side*6, row, "#")
        head(side*6, 8, "o")
        head(side*7, 8, "#")
        for row in (4, 6):
            for x in (7, 8):
                head(x*side, row, "#")

    shut = sleep or purr or (yawn and 2 <= i <= 9) or (groom and 3 <= i <= 9)
    if shut:
        for side in (-1, 1):
            for x in (2, 3, 4):
                head(side*x, 5 if purr and x == 3 else 6, "#")
            head(side*4, 7, "p")
    else:
        image.alpha_composite(glasses(4, name == "WATCHING"), (hx-17, hy+12))
    if yawn and shut:
        for y in range(7, 8+round(3*pulse)):
            for x in range(-1, 2):
                head(x, y, "#")
        head(0, 7+round(3*pulse), "p")
    if music:
        for x in range(-4, 5):
            head(x, -1, "v")
        for side in (-1, 1):
            for x, y in ((5, 0), (6, 1), (6, 2), (6, 3)):
                head(side*x, y, "v")
            for y in range(4, 8):
                for x in (6, 7):
                    head(x*side, y, "a" if x == 7 and y in (5, 6) else "v")

    def paw(x, y):
        for dy, line in enumerate((".##.", "#oo#", "#pp#", ".##.")):
            for dx, col in enumerate(line):
                if col != ".":
                    body(x+dx-1, y+dy-1, col)

    if typing:
        for y in range(18, 22):
            for x in range(-9, 10):
                col = "#" if abs(x) == 9 or y in (18, 21) else "k"
                if y == 19 and x == (4 if i % 6 < 3 else -4):
                    col = "a"
                body(x, y, col)
        for side in (-1, 1):
            paw(side*4, 16+round(side*math.sin(t*2)))
    elif wave or groom:
        lift = min(1, i/3, (11-i)/3)
        if groom:
            paw(-4, 17-round(lift*(6+math.sin(2*t))))
        else:
            paw(5+round(lift*(2+math.sin(3*t))), 17-round(8*lift))
    elif stretch or drag:
        for side in (-1, 1):
            paw(6*side, 15-round(8*pulse) if stretch else 12+round(side*math.sin(t)))
    elif purr and 2 <= i <= 9:
        for y, line in enumerate(("p.p", "ppp", ".p.")):
            for x, c in enumerate(line):
                if c != ".":
                    head(7+x, y-i//3, c)
    elif sleep:
        for y, line in enumerate(("www", ".w.", "www")):
            for x, c in enumerate(line):
                if c != ".":
                    head(7+x, y-i//4, c)
    return image, [hx, hy], None if shut else 12


def build():
    sheet = Image.new("RGBA", (960, 960))
    data = dict(image="billy.png", frameWidth=80, frameHeight=80, anchor=[40, 76],
                gaze=[encode(glasses(k, watch)) for watch in (False, True) for k in range(9)],
                animations={})
    preview = []
    for row, (name, ms) in enumerate(TIMES.items()):
        anim = dict(row=row, head=[], eyes=[], loop=row < 9, durationsMs=[ms]*12)
        data["animations"][name] = anim
        for i in range(12):
            tile, head, eyes = frame(name, i)
            sheet.paste(tile, (80*i, 80*row))
            anim["head"].append(head)
            anim["eyes"].append(eyes)
            if name in ("IDLE", "TYPING", "SLEEPING", "VIBING", "WAVE"):
                bg = Image.new("RGB", (96, 96), "#e5e3e3")
                bg.paste(tile, (8, 8), tile)
                preview.append(bg.resize((288, 288), Image.Resampling.NEAREST))
    sheet.save(ROOT / "billy.png")
    (ROOT / "billy.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    preview[0].save(ROOT / "billy-preview.gif", save_all=True, append_images=preview[1:],
                    duration=[ms for name, ms in TIMES.items() if name in
                              ("IDLE", "TYPING", "SLEEPING", "VIBING", "WAVE") for _ in range(12)], loop=0)


if __name__ == "__main__":
    build()
