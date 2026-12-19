"""Nyx's particle rig. Poses share a face, coat coordinates and floor anchor."""
import math

from PyQt6.QtGui import QColor


class ParticleCat:
    def __init__(self):
        self.springs = {}
        self.time = 0
        self.head_x = self.head_y = self.hip_x = self.floor = 0
        self.gaze_x = self.gaze_y = self.keys = self.paper = 0
        self.band = self.nap = self.reach = self.tap = self.rub = 0
        self.strike = self.alert = 0

    def spring(self, name, target, force=.14, damping=.55):
        # Semi-implicit integration on the app's fixed 20 ms animation clock.
        pos, velocity = self.springs.get(name, (0., 0.))
        velocity = velocity * damping + (target - pos) * force
        pos += velocity
        if abs(velocity) + abs(target - pos) < .001:
            pos, velocity = target, 0.
        self.springs[name] = pos, velocity
        return pos

    def advance(self, pet, state, dx, dy):
        self.time += .02
        t = self.time
        dragging = state == "DRAGGED"
        typing = state in ("TYPING", "TYPING_MUSIC")
        music = (state in ("VIBING", "TYPING_MUSIC") or pet.is_listening_to_music)
        music = music and state not in ("DRAGGED", "STRETCHING", "SLEEPING")
        self.band = self.spring("band", float(music))
        self.keys = self.spring("keys", float(typing), .20)
        self.paper = self.spring("paper", float(bool(pet.play.roll)), .11)
        self.nap = self.spring("nap", float(state == "SLEEPING"), .055, .61)
        self.rub = self.spring("rub", float(state == "PURRING"))
        self.alert = self.spring("alert", float(state == "WATCHING"))
        stretch = 0.
        if state == "STRETCHING":
            stretch = math.sin(math.pi * ((pet.tick_count - pet.stretch_start) % 60) / 60) ** 2
        self.reach = self.spring("reach", stretch)
        self.tap = self.spring("tap", self.strike if typing else 0, .42, .45)
        self.strike *= .71
        beat = math.sin(t * 10.5)
        lean = min(1., max(-1., dx / 46)) * max(0, 1 - math.hypot(dx, dy) / 90)
        self.head_x = self.spring("lean", 1.5 * lean + self.band * math.sin(t * 5.25)
                                  + self.rub * math.sin(t * 7) * .7 - self.nap * 2)
        self.hip_x = self.spring("swing", max(-5, min(5, -pet.drag_vx * .19)) if dragging else 0, .085, .72)
        self.floor = self.spring("lift", -4 if dragging else 0, .11, .68)
        pull = 4 + min(10, pet.current_stretch_rows * .45) if dragging else 0
        breath = .54 * math.sin(3.2 * t)
        bob = self.band * (beat - .35) + self.rub * .35 * math.sin(13 * t)
        self.head_y = self.spring("height", breath + bob + 10 * self.nap - pull
                                  - 6 * self.reach + self.paper + self.keys * .6 - self.alert * 1.5, .16, .62)
        distance = max(9., math.hypot(dx, dy))
        self.gaze_x = self.spring("gx", dx / distance * (1 - self.paper), .3, .35)
        self.gaze_y = self.spring("gy", (dy / distance - self.alert * .3) * (1 - self.paper) + self.paper, .3, .35)

    def draw(self, p, pet, state, cx, floor, size):
        p.save()
        p.setRenderHint(p.RenderHint.Antialiasing, False)
        p.translate(cx, floor - 32 * size + round(self.floor * size))
        # Snap edges to screen pixels, allowing sub-cell motion even at 2x.
        def box(x, y, w, h, color):
            l, u = round(x * size), round(y * size)
            p.fillRect(l, u, round((x + w) * size) - l, round((y + h) * size) - u, color)

        def pair(x, y, w, h, color):
            box(x, y, w, h, color)
            box(-x - w, y, w, h, color)

        coat = pet.settings.get("coat_preset", "black")
        def configured(key, default):
            return QColor(*(pet.settings.get(key + c, d) for c, d in zip("rgb", default)))

        fur = configured("matrix_", (24, 24, 27))
        if pet.is_angry and self.keys > .1:
            heat = min(1., max(0., (pet.typing_heat - .35) * 2))
            fur = QColor(*(round(a + (b - a) * heat) for a, b in zip(fur.getRgb(), (235, 40, 40))))
        nose = configured("matrix_nose_", (255, 144, 165))
        edge, ink = QColor("#fffaf3"), QColor("#171723")
        shade = fur.darker(130) if fur.lightness() > 50 else fur.lighter(165)
        ginger, dark = QColor("#ed8436"), QColor("#262532")
        calico = coat == "calico"
        tabby = coat == "ginger"
        tux = coat == "tuxedo"
        t = self.time
        # Tail follows a delayed curve behind the hips.
        tail = []
        for i in range(17):
            a = i / 16
            x = self.hip_x + 8 + 8 * math.sin(a * 2) + a*a * 1.5 * math.sin(t * 3 - a)
            y = 26 - (8 - self.nap * 6) * a*a + .8 * a * math.sin(t * 3.6) + self.band
            tail.append((x, y))
        def draw_tail(border):
            radius = 2.5 if border else 1.5
            for i, (x, y) in enumerate(tail):
                color = dark if calico else shade if tabby and i in (12, 13, 16) else fur
                box(x - radius, y - radius, radius*2, radius*2, edge if border else color)

        # Draw the outer silhouette first so overlapping limbs share one contour.
        draw_tail(True)
        for side in (-1, 1):
            x = self.hip_x + side * 5
            box(x-3, 28, 6, 3, edge)
            box(x-2, 30, 4, 2, edge)

        # Match the last cheek row exactly, even between grid cells.
        top = 16 + round(self.head_y * size) / size
        shoulder = round(self.head_x * size) / size
        widths = (11, 11, 11, 11, 12, 12, 12, 13, 13, 13, 13, 13, 12, 12, 11, 9)
        for row in range(16):
            a = row / 16
            x = shoulder * (1-a) + self.hip_x * a
            y = top + (31 - top) * a
            w = widths[row] + self.nap * math.sin(a * math.pi)
            h = (31 - top) / 16
            box(x-w, y, 2*w, h, edge)
            if row < 15 and y < 30:
                h = min(h, 30 - y)
                box(x-w+1, y, 2*w-2, h, fur)
                if tux and row < 12:
                    bib = 4 - row // 4
                    box(x-bib, y, 2*bib, h, edge)
                if calico:
                    box(x-w+1, y, 5, h, ginger if row < 9 else dark)
                    box(x+w-6, y, 5, h, dark if row < 9 else ginger)
                if tabby and row in (7, 8, 11, 12):
                    for side in (-1, 1):
                        box(x + (w-4 if side > 0 else 1-w), y, 3, h, shade)

        draw_tail(False)
        for side in (-1, 1):
            x = self.hip_x + side * 5
            sock = (ginger if side > 0 else dark) if calico else fur
            box(x-2, 28, 4, 3, edge if tux else sock)

        # Head, ears, whiskers and headphones always move as one unit.
        p.save()
        p.translate(round(self.head_x * size), round(self.head_y * size))
        for y, (x, width) in enumerate(((6, 3), (5, 5), (4, 6), (3, 7), (2, 8), (1, 9))):
            pair(x, y, width, 1, edge)
            if y:
                pair(x+1, y, width-2, 1, fur)
                if calico:
                    box(-x-width+1, y, width-2, 1, ginger)
                    box(x+1, y, width-2, 1, dark)
        pair(7, 2, 1, 1, nose)
        pair(6, 3, 2, 2, nose)
        for y, w in enumerate((5, 9, 10, 11, 12, 12, 13, 13, 13, 13, 12, 11), 4):
            box(-w, y, 2*w, 1, edge)
            if y == 4:
                pair(4, y, 4, 1, fur)
                continue
            box(1-w, y, 2*w-2, 1, fur)
            if calico and y < 14:
                patch = min(w-2, 9 - abs(y-7))
                box(1-w, y, patch, 1, ginger)
                box(w-patch-1, y, patch, 1, dark)
        if tabby:
            pair(3, 5, 1, 2, shade)
            box(-1, 5, 2, 3, shade)
            pair(9, 12, 2, 1, shade)
        pair(11, 12, 5, 1, edge)
        pair(11, 14, 4, 1, edge)
        closed = pet.is_blinking or self.nap > .45 or self.rub > .45 or self.reach > .65
        for side in (-1, 1):
            x = 5.5 * side
            if closed:
                color = ink if fur.lightness() > 145 and not calico else edge
                if self.rub > .45:
                    box(x-1.5, 9, 3, 1, color)
                    box(x-2.5, 10, 1, 1, color)
                    box(x+1.5, 10, 1, 1, color)
                else:
                    box(x-2.5, 10, 5, 1, color)
            else:
                box(x-2.5, 9, 5, 3, edge)
                box(x-1.5, 8, 3, 5, edge)
                px, py = x-1.5 + .8*self.gaze_x, 9 + .8*self.gaze_y
                box(px, py, 3, 3, ink)
                box(px+1, py+.35, 1, 1, edge)
        box(-1, 12, 2, 1, nose)
        if self.band > .01:
            p.save()
            p.setOpacity(min(1., self.band))
            p.translate(0, round((self.band - 1) * 3 * size))
            self.headphones(box, pair, t)
            p.restore()
        p.restore()

        # Moving forepaws share the same width and coat across all actions.
        keys, roll = max(0., self.keys), max(0., self.paper)
        if keys > .01:
            p.save()
            p.setOpacity(min(1., keys))
            y = 26 + (1-keys)*5
            box(-14, y, 28, 6, ink)
            box(-13, y+1, 26, 4, QColor("#777990"))
            for i in range(8):
                depth = max(0, self.tap * (-1 if i < 4 else 1)) if i in (2, 5) else 0
                box(-11.5 + 3*i, y+1+depth, 2, 2, edge)
            box(-5, y+4, 10, 1, edge)
            p.restore()
        if roll > .01:
            pet.play.draw(p, 0, 32*size, size, roll)
        for side in (-1, 1):
            mitt = edge if tux else (ginger if side > 0 else dark) if calico else fur
            x = self.hip_x + side * (5 + 3*self.reach)
            y = 29 - 4*keys - 7*roll - 10*self.reach + side * (
                self.tap * 1.8 + roll * 1.35 * math.sin(pet.play.feed * math.pi / 6))
            # A small tonal shadow gives raised paws depth without outlining joints.
            lift = min(1., max(keys, roll, self.reach))
            if lift > .01:
                pad = mitt.lighter(112 if mitt.lightness() > 80 else 155)
                p.save()
                p.setOpacity(lift)
                box(x-3, y-1, 6, 3, pad)
                box(x-2, y-2, 4, 5, pad)
                p.restore()
            if self.reach > .5:
                box(x-1, y+1, 2, 1, nose)
                box(x-1.5, y-1, 1, 1, nose)
                box(x+.5, y-1, 1, 1, nose)
            elif tux:
                box(x-1, y+1, 2, 1, QColor("#c8cad7"))
        p.restore()
        return (cx + round((self.head_x - 13) * size),
                floor - 32 * size + round(self.floor * size) + round(self.head_y * size))

    @staticmethod
    def headphones(box, pair, t):
        # Closed-back cans with a padded arch and a tiny pulsing level meter.
        rim, shell = QColor("#15152b"), QColor("#514b86")
        light, gloss = QColor("#ac9dff"), QColor("#ede6ff")
        mint = QColor("#76f2de")
        box(-6, -3, 12, 3, rim)
        box(-6, -2, 12, 1, light)
        for x, y, w, h in ((6, -2, 3, 3), (9, -1, 2, 3), (11, 1, 2, 3), (12, 4, 2, 4)):
            pair(x, y, w, h, rim)
            pair(x, y+1, w-1, h-1, light)
        pair(10, 6, 4, 9, rim)
        pair(9, 7, 7, 7, rim)
        pair(10, 8, 1, 5, shell)
        pair(12, 7, 2, 7, light)
        pair(11, 8, 4, 5, shell)
        pair(12, 7, 2, 1, gloss)
        pair(14, 8, 1, 4, light)
        pair(12, 10, 1, 2, mint)
        pair(13, 9 if math.sin(t * 10.5) > 0 else 10, 1, 2, mint)
