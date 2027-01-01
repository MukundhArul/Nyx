"""Sprite face hit testing in native atlas pixels, with a 20 ms clock."""


class FaceTouch:
    ROWS = ("RUB", "CHIN", "BOOP")

    def __init__(self, character, animations):
        self.billy = character == "billy"
        self.timings = {row: [(ms+19)//20 for ms in animations[row]["durationsMs"]]
                        for row in self.ROWS}
        self.reset()

    def reset(self):
        self.action = None
        self.frame = 0
        self.zone = None
        self.sustain_until = 0

    def hit(self, x, y):
        # Offsets relative to the moving head, measured from the ear tips.
        nose = 22 if self.billy else 25
        if abs(x) <= 4 and nose-3 <= y <= nose+2:
            return "BOOP"
        if abs(x) <= 12 and 4 <= y <= (12 if self.billy else 15):
            return "RUB"
        if abs(x) <= 10 and nose+3 <= y <= nose+12:
            return "CHIN"
        return None

    def start(self, action, now):
        self.reset()
        self.action = action
        self.next_frame = now + self.timings[action][0]

    def advance(self, now, x, y, cursor_x):
        # Only the pointer's horizontal travel counts. A swaying head cannot
        # pet itself. Leave extra room while the chin rises into the stroke.
        zone = self.hit(x, y)
        if self.action == "CHIN" and abs(x) <= 12 and 24 <= y <= 43:
            zone = "CHIN"
        if self.action == "RUB" and abs(x) <= 15 and 0 <= y <= 19:
            zone = "RUB"
        if zone not in ("RUB", "CHIN") or self.action not in (None, zone):
            self.zone = None
        elif zone != self.zone or now-self.last_move > 18:
            self.zone = zone
            self.origin = self.extreme = cursor_x
            self.last_move = now
        else:
            direction = 1 if self.extreme >= self.origin else -1
            if abs(self.extreme-self.origin) < 4 or direction*(cursor_x-self.extreme) > 0:
                if cursor_x != self.extreme:
                    self.extreme = cursor_x
                    self.last_move = now
            elif direction*(self.extreme-cursor_x) >= 4:
                # One deliberate reversal, never just a pass over the face.
                if not self.action:
                    self.start(zone, now)
                    self.zone = zone
                self.sustain_until = now + 28
                self.origin, self.extreme = self.extreme, cursor_x
                self.last_move = now

        while self.action and now >= self.next_frame:
            self.frame += 1
            # Loop only the contented middle beat until the rub stops.
            if self.frame == 16 and now < self.sustain_until:
                self.frame = 8
            times = self.timings[self.action]
            if self.frame == len(times):
                self.reset()
                return
            self.next_frame += times[self.frame]
