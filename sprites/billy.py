"""Bake Billy's animations from a grid of miniature keycaps. Requires Pillow."""
import base64
import io
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
TIMES = dict(IDLE=[80]*24, PURRING=[60]*24, TYPING=[40]*24,
             SLEEPING=[140]*24, VIBING=[60]*24, WATCHING=[80]*24,
             DRAGGED=[40]*24, STRETCHING=[60]*9+[120]*6+[60]*9,
             TYPING_MUSIC=[60]*24, GROOM=[60]*24, YAWN=[80]*24,
             WAVE=[60]*24, SETTLE=[40]*24, LAND=[20]*12, KEYS_OUT=[20]*8,
             EAR_FLICK=[40]*24, TILT=[60]*24, BLINK=[60]*24,
             SNEEZE=[80]*5+[60]*4+[100]+[40]*6+[60]*6+[80]*2,
             LOAF=[60]*8+[180]*8+[60]*8, DREAM=[160]*24, SHADES=[60]*24,
             RUB=[60]*24, CHIN=[60]*24, BOOP=[40]*24, PERCH=[100]*24)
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


def ease(x):
    x = max(0, min(1, x))
    return x*x*(3-2*x)


def frame(name, i):
    image = Image.new("RGBA", (80, 80))
    d = ImageDraw.Draw(image)
    dream = name == "DREAM"
    sneeze = name == "SNEEZE"
    shades = name == "SHADES"
    blink = name == "BLINK"
    hold = ease(i/8)*ease((23-i)/8)
    slope = round(3*hold) if name == "TILT" else 0
    loaf = hold if name == "LOAF" else 0
    rub, chin, boop = name == "RUB", name == "CHIN", name == "BOOP"
    stroke = hold*math.sin(i*math.pi/4)
    perch = name == "PERCH"
    gesture = name in ("PERCH", "RUB", "CHIN", "BOOP",
                       "EAR_FLICK", "TILT", "BLINK", "LOAF", "SHADES", "DREAM",
                       "SNEEZE", "GROOM", "WAVE", "YAWN", "STRETCHING")
    t = math.tau * i / (23 if gesture else 24)
    if rub or chin:
        t = stroke*.85
    pulse = (1 - math.cos(t)) / 2
    nap = ease(i/23) if name == "SETTLE" else float(name == "SLEEPING" or dream)
    landing = name == "LAND"
    release = name == "KEYS_OUT"
    sleep = nap == 1
    if name == "SETTLE" or landing or release:
        pulse = t = 0
    music = name in ("VIBING", "TYPING_MUSIC")
    typing = name.startswith("TYPING")
    wave = name == "WAVE"
    groom = name == "GROOM"
    drag = name == "DRAGGED"
    stretch = name == "STRETCHING"
    purr = name == "PURRING"
    yawn = name == "YAWN"
    # All motion snaps to single atlas pixels. The paws move on a
    # separate clock below the fixed y=47 seam during live typing.
    lift = ease(i/7)*ease((23-i)/7)
    reach = ease((i-3)/7)*ease((23-i)/7)
    swing = round(3*math.sin(t)) if drag else 0
    hx, hy = 33, 10 + round(2*pulse + 21*nap)
    if nap:
        hx -= round(6*nap)
        hy = 10 + round(33*nap - pulse)
    if music:
        hx += round(3*math.sin(t))
        hy += round(2*math.cos(2*t) - 2*pulse)
    elif purr:
        hy = 11 + round(1.5*math.sin(2*t))
    elif stretch:
        hy = 10 + round(2*ease(i/3)*(1-reach)*ease((23-i)/4) - 5*reach)
    elif yawn:
        hy = 10 - round(4*lift) + round(2*ease((i-15)/4)*ease((23-i)/4))
    elif drag:
        hy = 6
    elif landing:
        hy = (6, 8, 11, 14, 15, 14, 12, 10, 9, 9, 10, 10)[i]
    elif groom:
        hx -= round(3*lift)
        hy += round(lift*(3+2*math.sin(2*t)))
    elif wave:
        hx -= round(2*lift)
    elif name == "WATCHING":
        hx += round(2*math.sin(t))
        hy -= 1

    if slope:
        hx -= slope
        hy += round(hold)
    if sneeze:
        hy = (10, 10, 9, 8, 8, 9, 9, 8, 7, 6, 7, 10, 15, 19, 20, 18, 15, 12, 10, 9, 9, 10, 10, 10)[i]
        hx += round(3*ease((i-10)/4)*ease((19-i)/5))
    if shades:
        hy += round(2*math.sin(t)*hold)
    if loaf:
        hy = 10 + round(16*loaf+math.sin(t)*loaf)

    if perch:
        hx += round(2*hold*math.sin(t))
        hy += round(hold*(4+math.sin(2*t)))
    if rub:
        hx += round(2*stroke)
        hy += round(hold*3 + 2*stroke)
    if chin:
        hy -= round(6*hold + stroke)
        hx -= round(2*stroke)
    if boop:
        hy = (10, 8, 6, 5, 5, 6, 8, 10, 12, 13, 14, 13, 12, 11, 10, 9, 9, 10, 10, 10, 10, 10, 10, 10)[i]

    def head(x, y, color):
        dx = -round(slope*(6-y)/5)
        # Keep each ear tip joined to the two keys below it during a tilt.
        dy = -round(slope*(math.copysign(3, x) if y <= 1 else x)/5)
        if (name == "EAR_FLICK" or perch) and y < 3:
            start = 2 if x > 0 else 9
            twitch = max(0, 1-abs(i-start-3)/3)
            dx += round(math.copysign((3-y)*twitch, x))
            dy += round((3-y)*twitch/2)
        if sleep and x > 0 and y < 2:
            dx += round((2-y)*max(0, 1-abs(i-7)/2))
        key(d, hx-1+3*x+dx, hy+3*y+dy, color)

    def body(x, y, color):
        key(d, 32+3*x+swing, 10+3*y, color)

    # Jointed tail. Stroke the outside before laying down the orange center.
    # The tip lags behind the base. Fold it down as the shoulders sink.
    tail = [(32+3*x+swing, 67) for x in range(6, 12)]
    for n in range(1, 7):
        f = n/6
        bend = math.sin(t)*f*f + 0.55*math.sin(2*t)*f*(1-f)
        offset = round((5-3*nap)*bend)
        if landing:
            offset += round(3*f*math.sin(i*math.pi/5)*(1-i/11))
        tail.append((min(71, 65+swing+offset), 67-3*n+round((9*nap+6*loaf)*f)))
    tail.append((tail[-1][0]+3, tail[-1][1]))
    # Sweep the striped tip around the haunch, ending beside the paws.
    wrap = ease((nap-.18)/.82)
    if wrap:
        curled = [(53, 58), (56, 58), (59, 58), (62, 58), (65, 58),
                  (68, 61), (68, 64), (68, 67), (65, 70), (62, 70),
                  (59, 70), (56, 70), (53, 70), (50, 70), (47, 70),
                  (44, 70), (41, 70)]
        flick = round(3*max(0, 1-abs(i-14)/2)) if dream else round(pulse)
        # Route the tip around the flank instead of cutting through it.
        sweep = [(50, 61), (53, 61), (56, 61), (59, 61), (62, 61),
                 (65, 58), (68, 55), (71, 55), (74, 55), (74, 58),
                 (74, 61), (74, 64), (74, 67), (71, 67), (71, 70),
                 (68, 70), (65, 70)]
        start = tail
        tail = []
        for j, (mx, my) in enumerate(sweep):
            x, y = start[round(j*(len(start)-1)/(len(sweep)-1))]
            tx, ty = curled[j]
            if wrap < .5:
                tx, ty = mx, my
                amount = 2*wrap
            else:
                x, y = mx, my
                amount = 2*wrap-1
            tail.append((round(x+(tx-x)*amount),
                         round(y+(ty-y)*amount - flick*max(0, j-13)/3)))

    def draw_tail(start=0):
        stripes = (9, 13) if wrap else (6, 9)
        for x, y in tail[start:]:
            for ox, oy in ((-3, 0), (3, 0), (0, 3), (0, -3)):
                key(d, x+ox, y+oy, "#")
        for j, (x, y) in enumerate(tail[start:], start):
            key(d, x, y, "r" if j in stripes else "o")

    draw_tail()

    # A second arc of striped keycaps rises behind the resting cheek.
    if nap:
        back = round(18*nap)
        for row, width in enumerate((2, 4, 5, 6, 6, 7, 7, 7, 6, 5)):
            y = 43 + 3*row - round(2*pulse)
            for x in range(-width, width+1):
                col = "o"
                if abs(x) == width or row in (0, 9):
                    col = "#"
                elif (row in (1, 2) and x in (0, 3)) or (row in (4, 6) and x >= width-3):
                    col = "r"
                if 29+back+3*x >= 32:
                    key(d, 29+back+3*x, y, col)
    # One rounded silhouette, including the ears and the striped hips.
    widths = (6, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 7, 6)
    for y, width in enumerate(widths, 7):
        if y < 7 + round(7*nap+5*loaf):
            continue
        if stretch and 10 <= y <= 16:
            width -= round(reach)
        if drag:
            width -= 1
        for x in range(-width, width+1):
            col = "o"
            if abs(x) == width or y == 20:
                col = "#"
            elif (y in (13, 16) and abs(x) >= width-2) or (y in (14, 17) and abs(x) == width-1):
                col = "r"
            if nap and x > 0 and y < 20 and x >= width-3 and nap > .32:
                continue
            body(x, y, col)
    for side in (-1, 1):
        twitch = (0, 1, 2, 1, 0)[i%5] if dream and side == 1 and 5 <= i < 15 else 0
        if perch:
            twitch = round(hold*max(0, side*math.sin(t*3))*4)
        center = 32+swing+side*9-round((6+side*3)*nap)
        for y in range(17 + round(2*nap+5*loaf), 22):
            for n in (-1, 0, 1):
                key(d, center+3*n, 10+3*y-twitch,
                    "#" if n or y == 21 else "o")

    # Extend the shoulders to the moving head, keeping a solid belly.
    for y in range(hy+21, 43 + round(21*nap+15*loaf), 3):
        a = (y-hy-20)/max(1, 43+21*nap+15*loaf-hy-20)
        center = round(hx*(1-a)+(33+swing)*a)
        width = 7 if y >= hy+24 else 6
        for x in range(-width, width+1):
            key(d, center-1+3*x, y, "#" if abs(x) == width else "o")
    if wrap:
        draw_tail(6)
    if nap > .65:
        for x in range(-5, 6):
            head(x, 9, "#" if abs(x) == 5 else "o")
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
                if nap < .65 or side < 0:
                    head(x*side, row, "#")

    shut = nap >= 0.48 or purr or (yawn and lift > 0.4) or (groom and lift > 0.65)
    shut = shut or (sneeze and 10 <= i <= 17) or (blink and 8 <= i <= 15) or loaf > .8
    affection = (rub or chin) and 4 <= i <= 19
    shut = shut or affection
    shift = round(4*ease(nap/.48)) if nap and not shut else 0
    if boop:
        shift = -round(9*ease(i/5)*ease((14-i)/6))
    if shades:
        # Let the frames slip, nudge them up with a paw, then settle.
        shift = (0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 2, 0, -1, -2, -2, -1, 0, 0, 0, 0, 0, 0)[i]
    elif perch:
        shift = round(hold*3)
    elif blink:
        shift = round(6*hold)
    if perch and shift >= 2:
        for side in (-1, 1):
            head(side*3, 4, "#")
            d.point((hx+side*9, hy+13), fill="white")
    if blink and shift >= 4:
        for side in (-1, 1):
            for x in (2, 3, 4):
                head(side*x, 4 if shut and x == 3 else 5, "#" if shut or x == 3 else "o")
    if shut and not blink:
        for side in (-1, 1):
            for x in (2, 3, 4):
                head(side*x, 5 if (purr or affection) and x == 3 else 6, "#")
            head(side*4, 7, "p")
    else:
        lens = glasses(4, name == "WATCHING")
        if slope:
            for x in range(-5, 6):
                col = 1+3*(x+5)
                image.alpha_composite(lens.crop((col, 0, col+3, 9)),
                                      (hx-1+3*x, hy+12-round(slope*x/5)))
        else:
            image.alpha_composite(lens, (hx-17, hy+12+shift))
    if boop and 3 <= i <= 11:
        # The lenses spring up to reveal two round eyes, then drop back.
        for side in (-1, 1):
            head(side*3, 6, "#")
            d.point((hx+side*9, hy+18), fill="white")
        head(0, 7, "p")
        for side in (-1, 1):
            cx, cy = hx+side*(19+i), hy+10-i//2
            d.line((cx-2, cy, cx+2, cy), fill="#4acfd9")
            d.line((cx, cy-2, cx, cy+2), fill="#4acfd9")
    if affection:
        if chin:
            head(0, 8, "p")
            head(0, 9, "p")
        for r, line in enumerate(("p.p", "ppp", ".p.")):
            for c, color in enumerate(line):
                if color != ".":
                    key(d, 58+3*c, 10+3*r+round(2*stroke), color)
    if sneeze and 12 <= i <= 17:
        k = i-12
        for x, y in ((44+3*k, 39+k), (46+2*k, 42+2*k), (42+k, 44+3*k)):
            if k < 4:
                key(d, x, y, "a")
            else:
                d.point((x, y), fill="#c3ffff")
    if dream and 1 <= i <= 22:
        h = ease(i/5)*ease((23-i)/5)
        x, y = 54+round(2*math.sin(t)), 17+round(2*pulse)
        for dx, dy in ((-15, 11), (-11, 8)):
            key(d, x+dx, y+dy, "w")
        for row in range(-3, 4):
            width = round(h*(4-max(0, abs(row)-1)))
            if abs(row) <= round(3*h):
                for col in range(-width, width+1):
                    key(d, x+3*col, y+3*row, "w")
        if h > .8:
            for r, line in enumerate((".aaa..a", "a#aaaa.", ".aaa..a")):
                for c, color in enumerate(line):
                    if color != ".":
                        key(d, x-9+c*3+round(math.sin(t*2)), y-3+r*3, color)
    if yawn and shut:
        for y in range(7, 8+round(3*reach)):
            for x in range(-1, 2):
                head(x, y, "#")
        head(0, 7+round(3*reach), "p")
    if music:
        for x in range(-4, 5):
            head(x, -1, "v")
        for side in (-1, 1):
            for x, y in ((5, 0), (6, 1), (6, 2), (6, 3)):
                head(side*x, y, "v")
            for y in range(4, 8):
                for x in (6, 7):
                    head(x*side, y, "a" if x == 7 and y in (5, 6) else "v")

    def paw(side, x, y, amount=1):
        if amount <= 0:
            return
        px = round(33+swing + side*9*(1-amount) + amount*x)
        py = round(69 + amount*(y-69))
        for dy, line in enumerate((".##.", "#oo#", "#pp#", ".##.")):
            for dx, col in enumerate(line):
                if col != ".":
                    key(d, px+3*dx-5, py+3*dy-5, col)

    if typing or release:
        drop = ease(i/7) if release else 0
        tap = 0 if release else math.cos(2*t)
        for y in range(18, 22):
            for x in range(-9, 10):
                col = "#" if abs(x) == 9 or y in (18, 21) else "k"
                if y == 19 and x*tap > 3 and abs(x) == 4:
                    col = "a"
                pos = 10+3*y+round(12*drop)
                if pos < 76:
                    key(d, 32+3*x, pos, col)
        d.rectangle((0, 76, 79, 79), fill=(0, 0, 0, 0))
        for side in (-1, 1):
            paw(side, side*12, 59+side*3*tap, 1-drop)
    elif rub:
        for side in (-1, 1):
            paw(side, side*12, 56+side*4*stroke, hold)
    elif shades:
        paw(1, 16, hy+21+shift, ease((i-3)/7)*ease((23-i)/7))
        if 14 <= i <= 18:
            x = hx-9+i-16
            d.line((x-2, hy+13, x+2, hy+13), fill="white")
            d.line((x, hy+11, x, hy+15), fill="white")
    elif wave:
        paw(1, 20+4*math.sin(3*t), 39+2*math.cos(3*t), lift)
    elif groom:
        paw(-1, -11+2*math.sin(2*t), 43-4*math.sin(2*t), lift)
    elif stretch or drag or landing:
        for side in (-1, 1):
            if stretch:
                paw(side, side*(17+4*reach), 32, ease((i-2)/9)*ease((23-i)/8))
            else:
                paw(side, side*18, 46+3*side*math.sin(t), ease(1-i/6) if landing else 1)
    elif sleep and not dream and 2 <= i <= 21:
        # A tiny floating Z built from the same ivory keys as the fish bubble.
        x, y = 51+round(i/4+2*math.sin(t)), 27-i
        for row, line in enumerate(("www", ".w.", "www")):
            for col, color in enumerate(line):
                if color != "." and (4 <= i <= 19 or col == 1):
                    key(d, x+3*col, y+3*row, color)
    elif purr and 1 <= i <= 22:
        symbol = ("p.p", "ppp", ".p.")
        for y, line in enumerate(symbol):
            for x, c in enumerate(line):
                if c != "." and (3 <= i <= 20 or x == 1):
                    key(d, hx+20+x*3+round(2*math.sin(t)), hy+y*3-round(i*0.4), c)
    return image, [hx, hy], None if shut or slope or (shades and 6 <= i <= 19) else 12+shift


def build():
    sheet = Image.new("RGBA", (80*24, 80*len(TIMES)))
    data = dict(image="billy.png", frameWidth=80, frameHeight=80, anchor=[40, 76],
                gaze=[encode(glasses(k, watch)) for watch in (False, True) for k in range(9)],
                animations={})
    preview, delays = [], []
    for row, (name, ms) in enumerate(TIMES.items()):
        anim = dict(row=row, head=[], eyes=[], loop=row < 9 or name == "PERCH", durationsMs=ms)
        data["animations"][name] = anim
        for i in range(len(ms)):
            tile, head, eyes = frame(name, i)
            sheet.paste(tile, (80*i, 80*row))
            anim["head"].append(head)
            anim["eyes"].append(eyes)
    for name in ("IDLE", "WAVE", "WATCHING", "DRAGGED", "LAND", "TYPING",
                 "KEYS_OUT", "VIBING", "TYPING_MUSIC", "VIBING", "PURRING",
                 "GROOM", "STRETCHING", "YAWN", "SETTLE", "SLEEPING", "WAKE"):
        row = "SETTLE" if name == "WAKE" else name
        indices = range(len(TIMES[row]))
        y = 80*data["animations"][row]["row"]
        for i in reversed(indices) if name == "WAKE" else indices:
            tile = sheet.crop((80*i, y, 80*i+80, y+80))
            bg = Image.new("RGB", (96, 96), "#e5e3e3")
            bg.paste(tile, (8, 8), tile)
            preview.append(bg.resize((288, 288), Image.Resampling.NEAREST))
            delays.append(20 if name == "WAKE" else TIMES[row][i])
    sheet.save(ROOT / "billy.png")
    (ROOT / "billy.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    preview[0].save(ROOT / "billy-preview.gif", save_all=True, append_images=preview[1:],
                    duration=delays, loop=0)


if __name__ == "__main__":
    build()
