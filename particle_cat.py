"""Nyx's particle rig. Poses share a face, coat coordinates and floor anchor."""
import math

from PyQt6.QtGui import QColor


def ease(x):
    x = max(0., min(1., x))
    return x*x*(3-2*x)


class ParticleCat:
    SETTLE_TICKS = 58
    WAKE_TICKS = 19
    QUICK_WAKE_TICKS = 11

    def __init__(self):
        self.springs = {}
        self.time = 0
        self.curl = self.sleep_time = 0.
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
        # Reverse from the current pose on interruption, without overshooting
        # the floor. Keys and dragging need a faster response than a quiet wake.
        if state == "SLEEPING":
            self.curl = min(1., self.curl + 1/self.SETTLE_TICKS)
            self.sleep_time += .02
        else:
            ticks = self.QUICK_WAKE_TICKS if typing or dragging else self.WAKE_TICKS
            self.curl = self.curl - 1/ticks
            if self.curl < 1e-9:
                self.curl = 0.
                self.sleep_time = 0.
        self.nap = ease(self.curl)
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
        awake_x = self.spring("lean", 1.5 * lean + self.band * math.sin(t * 5.25)
                              + self.rub * math.sin(t * 7) * .7)
        self.head_x = awake_x*(1-self.nap) - 5*self.nap
        self.hip_x = self.spring("swing", max(-5, min(5, -pet.drag_vx * .19)) if dragging else 0, .085, .72)
        self.floor = self.spring("lift", -4 if dragging else 0, .11, .68)
        pull = 4 + min(10, pet.current_stretch_rows * .45) if dragging else 0
        breath = .54 * math.sin(3.2 * t)
        bob = self.band * (beat - .35) + self.rub * .35 * math.sin(13 * t)
        awake_y = self.spring("height", breath + bob - pull - 6*self.reach
                              + self.paper + self.keys*.6 - self.alert*1.5, .16, .62)
        self.head_y = awake_y*(1-self.nap) + self.nap*(12.25 + .22*math.cos(self.sleep_time*1.65))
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
        # The haunch rises behind the cheek as the spine folds. Breathing
        # moves the upper arc while the chin and paws remain on the ground.
        nap = self.nap
        breath = math.sin(self.sleep_time*1.65)
        wrap = ease((self.curl-.24)/.76)
        tuck = ease((self.curl-.10)/.78)
        tail = []
        lower = ease(self.curl*1.6)
        for i in range(17):
            a = i/16
            x = self.hip_x + 8 + 8*math.sin(a*2) + a*a*1.5*math.sin(t*3-a)
            y = 26 - 8*a*a + .8*a*math.sin(t*3.6) + self.band
            # Sweep the tip down first, then curl it across the front paws.
            if not self.curl:
                tail.append((x, y))
                continue
            angle = a*2.15
            tx = 10 + 6*math.cos(angle) - 6*a*a + .45*a*breath
            ty = 22 + 7.4*math.sin(angle) - a*a*.2
            tail.append((x+(tx-x)*wrap, y+(ty-y)*lower))

        def draw_tail(radius, color, start=0):
            for i in range(start, len(tail)):
                x, y = tail[i]
                fill = shade if color is not edge and tabby and i in (12, 13, 16) else color
                if i == 16 and wrap > .35:
                    # Cut the corners off the exposed tip.
                    box(x-radius, y-radius+1, radius*2, radius*2-2, fill)
                    box(x-radius+1, y-radius, radius*2-2, radius*2, fill)
                else:
                    box(x-radius, y-radius, radius*2, radius*2, fill)

        tail_color = dark if calico else fur
        draw_tail(2.5, edge)
        if nap:
            right = 11 + 6*nap
            height = 11 + nap*(6+breath*.75)
            for j, inset in enumerate((7, 5, 3, 2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 3, 5)):
                y = 31-height*(17-j)/17
                w = right-inset
                box(0, y, w, height/17, edge)
                if 0 < j < 16:
                    box(0, y, w-1, height/17, fur)
                    if calico:
                        box(w-6, y, 5, height/17, dark if j < 9 else ginger)
                    if tabby and j in (3, 4, 7, 8):
                        box(w-5, y, 4, height/17, shade)
        paws = [self.hip_x + s*5 - tuck*(5+1.5*s) for s in (-1, 1)]
        for x in paws:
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
            w = widths[row] - nap*a*3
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

        draw_tail(1.5, tail_color)
        for side, x in zip((-1, 1), paws):
            sock = (ginger if side > 0 else dark) if calico else fur
            box(x-2, 28, 4, 3, edge if tux else sock)

        # Head, ears, whiskers and headphones always move as one unit.
        p.save()
        p.translate(round(self.head_x * size), round(self.head_y * size))
        # An occasional sleepy twitch moves only the left ear tip.
        flick = nap*max(0., 1-abs(self.sleep_time % 8 - 4.6)/.22)
        for y, (x, width) in enumerate(((6, 3), (5, 5), (4, 6), (3, 7), (2, 8), (1, 9))):
            twitch = flick*max(0, 2-y)
            box(x, y, width, 1, edge)
            box(-x-width-twitch, y, width, 1, edge)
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
            if nap > .72 and y >= 6:
                box(w-1, y, 1, 1, dark if calico else shade)
            if calico and y < 14:
                patch = min(w-2, 9 - abs(y-7))
                box(1-w, y, patch, 1, ginger)
                box(w-patch-1, y, patch, 1, dark)
        if tabby:
            pair(3, 5, 1, 2, shade)
            box(-1, 5, 2, 3, shade)
            pair(9, 12, 2, 1, shade)
        for y, length in ((12, 5), (14, 4)):
            box(-11-length, y, length, 1, edge)
            box(11, y, length-2*nap, 1, edge if nap < .72 else shade)
        closed = (pet.is_blinking and not self.curl) or self.curl > .36 or self.rub > .45 or self.reach > .65
        for side in (-1, 1):
            x = 5.5 * side
            if .17 < self.curl <= .36:
                box(x-2.5, 10, 5, 2, edge)
                box(x-1, 10, 2, 2, ink)
            elif closed:
                color = ink if fur.lightness() > 145 and not calico else edge
                if self.curl > .36:
                    if calico and side < 0:
                        color = ink
                    box(x-2.5, 10, 1, 1, color)
                    box(x-1.5, 10.75, 3, 1, color)
                    box(x+1.5, 10, 1, 1, color)
                    if self.curl > .65:
                        box(x+side*1.5-1, 12.5, 2, .6, nose)
                elif self.rub > .45:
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

        if tuck:
            for side, x in zip((-1, 1), paws):
                sock = edge if tux else (ginger if side > 0 else dark) if calico else fur
                box(x-2.5, 30-2*tuck, 5, 1+2*tuck, shade if not tux else edge)
                box(x-2, 30-tuck, 4, 1+tuck, sock)
                box(x-1, 30, .5, 1, shade)
                box(x+.5, 30, .5, 1, shade)
        if wrap:
            # Only the curling end passes in front of the body.
            front = 16-round(10*wrap)
            draw_tail(2, dark if calico else shade, front)
            draw_tail(1.5, tail_color, front)
        if self.curl > .8:
            # A small pixel Z drifts away on each exhale. No font or particles
            # survive the transition back to the awake pose.
            phase = ((self.sleep_time-1.15)/3.8) % 1
            if phase < .72:
                puff = QColor("#b4e3ff")
                puff.setAlphaF(ease((self.curl-.8)*5)*math.sin(math.pi*phase/.72)**2)
                x, y = 7 + 7*phase, 9 - 15*phase
                for j, row in enumerate(("#####", "...#.", "..#..", ".#...", "#####")):
                    for k, char in enumerate(row):
                        if char == "#":
                            box(x+k, y+j, 1, 1, puff)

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
        for side, paw_x in zip((-1, 1), paws):
            mitt = edge if tux else (ginger if side > 0 else dark) if calico else fur
            x = paw_x + side*3*self.reach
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
