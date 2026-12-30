import json
import unittest
from dataclasses import asdict

from src.alice.audit import Audit, CheckedWorld
from src.alice.world import FESTIVALS, JOBS, NAMES, World, routine


class LivingVillage(unittest.TestCase):
    def test_jobs_and_routines(self):
        self.assertEqual(set(JOBS), set(NAMES))
        self.assertEqual([JOBS[n]["job"] for n in NAMES],
                         "gardener librarian carpenter merchant pathkeeper weaver".split())
        for name in NAMES:
            self.assertTrue(JOBS[name]["home"] and JOBS[name]["craft"])
            self.assertEqual([routine(name, 24 + h) for h in (7, 8, 12, 15, 18, 22)],
                             ["resting", "morning work", "midday errand", "afternoon market",
                              "evening wind-down", "resting"])

    def test_festivals(self):
        for index, title in enumerate(("Spring Blossom Fair", "Midsummer Lantern Evening",
                                       "Autumn Harvest Gathering", "Winter Hearth Feast")):
            w = World(hour=index * 504 + 6 * 24 - 1)
            self.assertIsNone(w.festival_today())
            w.tick()
            self.assertEqual(w.festival_today()["name"], title)
            self.assertTrue(w.festival_today()["activity"])
            for _ in range(24):
                w.tick()
            self.assertIsNone(w.festival_today())

    def test_moods(self):
        def moods(hour, weather):
            seed = next(i for i in range(100) if World(i, hour).conditions[1] == weather)
            w = World(seed, hour - 1)
            w.tick()
            return w.village_snapshot()["moods"]

        rain = moods(8, "rain")
        self.assertGreater(rain["Mira"], rain["Sol"])
        self.assertGreater(moods(8, "clear")["Sol"], rain["Sol"])
        self.assertGreater(moods(152, "clear")["Sol"], moods(8, "clear")["Sol"])
        self.assertGreater(moods(8, "clear")["Sol"], moods(12, "clear")["Sol"])

    def test_encounters_and_restore(self):
        w = World(hour=11)
        w.tick()
        self.assertEqual(set(w.bonds), {"Mira-Sol", "Pia-Sol", "Ivo-Jun", "Jun-Uma", "Ivo-Uma"})
        before = w.bonds.copy()
        restored = World(**json.loads(json.dumps(asdict(w))))
        for _ in range(2):
            w.tick()
            self.assertEqual(w.bonds, before)
        w.tick()
        self.assertGreater(w.bonds["Ivo-Jun"], before["Ivo-Jun"])
        for _ in range(3):
            restored.tick()
        self.assertEqual(restored, w)
        self.assertEqual(len(w.village_log), 10)

    def test_decay(self):
        w = World()
        w.tick()
        item = next(iter(w.expiry))
        for remaining, state in ((60, "fresh"), (24, "worn"), (12, "fading"), (1, "fading")):
            while w.expiry[item] - w.hour > remaining:
                w.tick()
            self.assertEqual(w.village_snapshot()["items"][item], state)
        w.tick()
        self.assertNotIn(item, w.objects)
        self.assertNotIn(item, w.expiry)
        for lasting in ("book", "cup"):
            self.assertEqual(w.item_condition(lasting), "lasting")

    def test_ninety_days(self):
        w = CheckedWorld(seed=31)
        w.audit = audit = Audit()
        audit.scan(JOBS, FESTIVALS)
        for _ in range(90 * 24):
            w.tick()
            audit.scan(json.dumps(w.village_snapshot()))
            if w.hour % 24 in (12, 15):
                audit.scan(w.village_log)
            self.assertLessEqual(len(w.village_log), 40)
        self.assertEqual(len(w.village_log), 40)
        self.assertEqual(audit.hours, 2160)
        self.assertEqual(audit.errors, [])
        self.assertEqual(audit.hits, [])
