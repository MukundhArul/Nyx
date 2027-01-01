"""Idle gestures for the two sprite companions, timed in 20 ms simulation steps."""
from dataclasses import dataclass
import random
from datetime import datetime


@dataclass(frozen=True)
class Personality:
    pause: tuple[int, int]  # seconds
    greeting_delay: int  # ticks within the inner cursor radius
    greeting_pause: tuple[int, int]  # seconds
    groom: int
    watch: int
    yawn: int
    signature: str


PROFILES = {
    "nyx": Personality((8, 13), 16, (18, 30), 6, 2, 2, "CUDDLE"),
    "billy": Personality((5, 9), 7, (10, 18), 2, 7, 1, "SHADES"),
}


def gestures(character):
    return ("GROOM", "WATCHING", "YAWN", "WAVE", "EAR_FLICK", "TILT", "BLINK",
            "SNEEZE", "LOAF", PROFILES[character].signature)


class Behavior:
    def __init__(self, character, animations, rng=None):
        self.profile = PROFILES[character]
        self.rng = rng or random.Random()
        self.lengths = {name: (sum(animations[name]["durationsMs"]) + 19) // 20
                        for name in gestures(character)}
        self.sleep_ms = sum(animations["SLEEPING"]["durationsMs"])
        self.dream_ms = sum(animations["DREAM"]["durationsMs"])
        self.sneeze_after = 0
        self.last = None
        self.wave_after = 0
        self.petted_until = 0
        self.busy_until = 0
        self.interrupt()
        self.armed = True

    def interrupt(self):
        # Discard pending gestures. Keep cooldowns across short interruptions.
        self.armed = False
        self.action = None
        self.due = None
        self.near_since = None

    def typed(self, now):
        self.interrupt()
        self.busy_until = now + 50*12

    def petted(self, now):
        self.interrupt()
        self.petted_until = now + 50*20

    def _pause(self, bounds):
        return self.rng.randint(bounds[0]*50, bounds[1]*50)

    def sleep_pose(self, elapsed_ms):
        # Join at the resting frame of a completed breath. Keep SLEEPING as
        # the logical state so any input can still reverse the settle pose.
        rest = 4*self.sleep_ms
        phase = elapsed_ms % (rest+self.dream_ms)
        if phase < rest:
            return "SLEEPING", phase % self.sleep_ms
        return "DREAM", phase-rest

    def _choose(self, now, idle_seconds, near):
        p = self.profile
        night = datetime.now().hour not in range(7, 22)
        # Mouse movement resets idle_seconds, so a user reading or browsing
        # gets different gestures from a desktop nearing its sleep threshold.
        weights = {
            "EAR_FLICK": 3,
            "TILT": 7 if near else 2,
            "BLINK": 6 if now < self.petted_until else 2,
            "LOAF": 5 if idle_seconds >= 12 or night else 1,
            p.signature: 4,
            "GROOM": p.groom + (5 if now < self.petted_until else 0),
            "WATCHING": p.watch + (4 if near else 0),
            "YAWN": p.yawn + (10 if idle_seconds >= 18 else 0) + (3 if night else 0),
        }
        if now >= self.sneeze_after:
            weights["SNEEZE"] = 1
        weights.pop(self.last, None)
        return self.rng.choices(list(weights), list(weights.values()))[0]

    def advance(self, now, distance, idle_seconds, sleep_after):
        """Called only while free to act. Distance is in desktop grid units."""
        if self.action:
            if now < self.end:
                return
            self.interrupt()

        if distance > 34:
            self.armed = True
        if distance >= 22:
            self.near_since = None

        # Leave the last seconds for settling. A late gesture would be cut
        # short by sleep. A fresh input resets the app's inactivity counter.
        if sleep_after - idle_seconds <= 3:
            self.interrupt()
            return
        p = self.profile
        if self.due is None:
            self.due = now + self._pause(p.pause)
            if now < self.busy_until:
                self.due += self._pause((2, 4))

        if distance < 22 and self.armed:
            if self.near_since is None:
                self.near_since = now
            if now - self.near_since < p.greeting_delay:
                return
            self.armed = False
            if now >= self.wave_after and self.last != "WAVE":
                self.action = "WAVE"
                self.wave_after = now + self._pause(p.greeting_pause)
        if not self.action and now >= self.due:
            self.action = self._choose(now, idle_seconds, distance < 22)
        if self.action:
            if self.action == "SNEEZE":
                self.sneeze_after = now + self._pause((90, 180))
            self.last = self.action
            self.end = now + self.lengths[self.action]
