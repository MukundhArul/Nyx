"""Transient Nyx gestures. Distances are in matrix cells, time in 20 ms ticks."""

import math
from PyQt6.QtGui import QColor


class ParticlePlay:
    def __init__(self):
        self.previous = None
        self.stroke = self.roll = 0
        self.feed = self.target = 0
        self.opening = 0

    def scroll(self, delta):
        if not self.roll:
            self.feed = self.target = 0
            self.opening = 0
        # Limit queued travel so a scroll reversal takes effect immediately.
        step = -max(-4, min(4, delta)) * 6
        pending = self.target - self.feed
        if pending * step < 0:
            pending = 0
        self.target = self.feed + max(-24, min(24, pending + step))
        self.roll = 55
        self.stroke = 0

    def advance_roll(self):
        self.roll -= 1
        self.opening = min(10, self.opening+1, self.roll)
        speed = 2 if abs(self.target - self.feed) > 10 else 1
        self.feed += max(-speed, min(speed, self.target - self.feed))

    def advance(self, x, y):
        """Return True for a head rub. Never store a cursor trail."""
        last = self.previous
        self.previous = x, y
        if self.roll:
            self.advance_roll()
            return False
        if last is None:
            return False
        dx = x - last[0]
        if 5 <= x <= 22 and 1 <= y <= 9:
            # Require deliberate travel within the forehead, not a fly-by.
            if 5 <= last[0] <= 22 and 1 <= last[1] <= 9:
                self.stroke = max(0, self.stroke - .15) + min(3, abs(dx))
            return self.stroke >= 9
        self.stroke = 0
        return False

    def draw_sheet_roll(self, painter, center, floor, size, character):
        amount = .5 - .5 * math.cos(math.pi * self.opening / 10)
        if not amount:
            return
        self.draw(painter, center, floor, size, amount)
        fur, edge, pads = {
            "nyx": ("#31313c", "#090910", "#ffa6b2"),
            "billy": ("#f6b455", "#121119", "#d56125"),
            "toothless": ("#373737", "#080809", "#999999"),
        }[character]
        painter.save()
        painter.setOpacity(amount)
        painter.translate(center, floor)
        stamp = (".####.", "#oooo#", "#oooo#", "#popp#", ".####.")
        for side in (-1, 1):
            x = (side * 5 - 3) * size
            y = round(size * (-12 + 4*(1-amount) + side*1.5*math.sin(self.feed*math.pi/6)))
            for j, row in enumerate(stamp):
                for k, c in enumerate(row if side == -1 else row[::-1]):
                    if c != ".":
                        color = edge if c == "#" else pads if c == "p" else fur
                        painter.fillRect(x+k*size, y+j*size, size, size, QColor(color))
        painter.restore()

    def draw(self, painter, cx, floor, size, amount):
        painter.save()
        painter.translate(cx - 17 * size, floor - 32 * size + round((1 - amount) * 6 * size))
        painter.setOpacity(min(1., amount))
        painter.scale(size, size)
        white, shade, ink = QColor("#fffaf0"), QColor("#c2c8df"), QColor("#383650")
        pink = QColor("#ff94ae")
        def box(x, y, w, h, color):
            painter.fillRect(x, y, w, h, color)

        if amount > .01:
            # A curling receipt with scrolling paw prints and a hollow spindle.
            length = max(1, round(25 * amount))
            end = 15 - length
            box(end, 27, length, 6, ink)
            box(end, 28, length, 4, white)
            for x in range(end + 1, 12):
                if (x + self.feed) % 7 == 0:
                    box(x, 29, 2, 2, shade)
                    box(x, 28, 1, 1, pink)
                    box(x + 2, 28, 1, 1, pink)
            box(end - 1, 26, 2, 5, ink)
            box(end, 26, 2, 4, white)
            box(10, 22, 15, 10, ink)
            box(9, 24, 17, 6, ink)
            box(11, 23, 12, 8, white)
            box(10, 24, 14, 6, white)
            box(11, 29, 11, 2, shade)
            box(20, 23, 4, 8, shade)
            box(19, 24, 6, 6, shade)
            box(21, 25, 2, 4, ink)
            box(20, 26, 4, 2, ink)
            box(12, 23 + self.feed % 6, 6, 1, shade)
        painter.restore()
