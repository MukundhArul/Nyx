"""Exercise idle decisions without real-time waits, input hooks or Qt."""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from behavior import Behavior, PROFILES


def companion(name):
    atlas = json.loads((ROOT / "sprites" / (name + ".json")).read_text(encoding="utf8"))
    return Behavior(name, atlas["animations"], random.Random(9))


class BehaviorTests(unittest.TestCase):
    @patch("behavior.datetime")
    def test_hour_of_browsing(self, clock):
        clock.now.return_value.hour = 12
        stats = {}
        for name, profile in PROFILES.items():
            pet = companion(name)
            actions = []
            sneeze = -99999
            now = 0
            while now < 3600*50:
                pet.advance(now, 60, 0, 30)
                self.assertIsNone(pet.action)
                self.assertTrue(profile.pause[0]*50 <= pet.due-now <= profile.pause[1]*50)
                pet.advance(pet.due, 60, 0, 30)
                self.assertIsNotNone(pet.action)
                self.assertNotEqual(pet.action, actions[-1] if actions else None)
                if pet.action == "SNEEZE":
                    self.assertGreaterEqual(pet.due-sneeze, 90*50)
                    sneeze = pet.due
                actions.append(pet.action)
                now = pet.end
                pet.advance(now-1, 60, 0, 30)
                self.assertEqual(pet.action, actions[-1])
            self.assertEqual(set(actions), set(pet.lengths)-{"WAVE"})
            self.assertNotIn("DREAM", actions)
            stats[name] = Counter(actions)
        self.assertGreater(sum(stats["billy"].values()), sum(stats["nyx"].values()))
        self.assertEqual(stats["billy"].most_common(1)[0][0], "WATCHING")
        self.assertEqual(stats["nyx"].most_common(1)[0][0], "GROOM")

    def test_greeting_requires_dwell_departure_and_cooldown(self):
        for name in PROFILES:
            pet = companion(name)
            delay = pet.profile.greeting_delay
            pet.advance(0, 10, 0, 30)
            pet.advance(delay-1, 25, 0, 30)
            pet.advance(delay, 10, 0, 30)
            self.assertIsNone(pet.action)
            pet.advance(2*delay, 10, 0, 30)
            self.assertEqual(pet.action, "WAVE")
            pet.advance(pet.end, 10, 0, 30)
            pet.advance(pet.due, 10, 0, 30)
            self.assertNotEqual(pet.action, "WAVE")
            pet.advance(pet.end, 60, 0, 30)
            pet.advance(pet.wave_after-1-delay, 10, 0, 30)
            pet.advance(pet.wave_after-1, 10, 0, 30)
            self.assertNotEqual(pet.action, "WAVE")
            pet.advance(pet.wave_after+100, 10, 0, 30)
            self.assertNotEqual(pet.action, "WAVE")
            pet.interrupt()
            now = pet.wave_after + 200
            pet.advance(now, 60, 0, 30)
            pet.advance(now+1, 10, 0, 30)
            pet.advance(now+1+delay, 10, 0, 30)
            self.assertEqual(pet.action, "WAVE")

    def test_interruptions_do_not_queue_gestures(self):
        for name in PROFILES:
            pet = companion(name)
            pet.advance(0, 60, 0, 30)
            normal = pet.due
            pet.typed(normal-1)
            pet.rng.seed(9)
            pet.advance(normal, 60, 0, 30)
            self.assertGreaterEqual(pet.due-normal, normal+100)
            pet.advance(pet.due, 60, 28, 30)
            self.assertIsNone(pet.action)
            self.assertIsNone(pet.due)
            pet.advance(5000, 60, 0, 30)
            self.assertIsNone(pet.action)
            self.assertGreater(pet.due, 5000)


if __name__ == "__main__":
    unittest.main()
