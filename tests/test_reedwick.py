"""Tests for Item 17: Reedwick and beyond (preparation, geography, people, lost-and-recover, returning changed)."""
import unittest
from src.alice.journey import Journey, REEDWICK_MAP, REEDWICK_PEOPLE, find_reedwick_route, reedwick_eval
from src.alice.life import Life
from src.alice.village import leaks


class ReedwickTests(unittest.TestCase):
    def test_geography_consistency_and_route_learning(self):
        for place, neighbours in REEDWICK_MAP.items():
            for nb in neighbours:
                self.assertIn(place, REEDWICK_MAP[nb])
        path = find_reedwick_route("landing", "mill road")
        self.assertEqual(path[0], "landing")
        self.assertEqual(path[-1], "mill road")
        for a, b in zip(path, path[1:]):
            self.assertIn(b, REEDWICK_MAP[a])

        j = Journey()
        learned = j.learn_route("landing", "allotment")
        self.assertGreaterEqual(len(learned), 2)
        self.assertIn("landing->allotment", j.known_routes)

    def test_preparation_and_lost_and_recover(self):
        j = Journey()
        not_ready = j.prepare(stage=1, energy=16, bag=[])
        self.assertFalse(not_ready["ready"])
        ready = j.prepare(stage=3, energy=16, bag=["apple", "book"], weather="rain")
        self.assertTrue(ready["ready"])
        self.assertIn("rain cloak", ready["supplies"])

        lost = j.wander_off_route("river bluff")
        self.assertTrue(lost["lost"])
        self.assertTrue(j.off_route)
        rec = j.recover_route("landing")
        self.assertTrue(rec["recovered"])
        self.assertFalse(j.off_route)
        self.assertEqual(j.location, "Reedwick landing")
        self.assertEqual(leaks(lost["observation"] + " " + rec["note"]), [])

    def test_full_journey_meets_people_and_returns_changed(self):
        life = Life()
        life.learning["stage"] = 3
        self.assertTrue(life.journey.start(3, True, 60))
        while life.journey.itinerary:
            life.step()
        self.assertEqual(life.journey.location, "home")
        self.assertEqual(set(life.journey.milestones), {"craft", "garden", "teaching", "writing"})
        self.assertTrue({"Bram", "Nell", "Teo", "Ona"}.issubset(set(life.journey.people_met)))
        self.assertGreater(len(life.journey.known_routes), 0)
        self.assertEqual(len(life.journey.changes_brought_home), 1)
        self.assertIn("returned from Reedwick changed", life.journey.changes_brought_home[0])
        self.assertEqual(leaks(life.journey.changes_brought_home[0]), [])

    def test_reedwick_eval(self):
        ev = reedwick_eval()
        self.assertTrue(ev["geography_symmetric"])
        self.assertTrue(ev["prepared"])
        self.assertTrue(ev["lost_and_recovered"])
        self.assertEqual(ev["leak_hits"], 0)
        self.assertEqual(len(REEDWICK_PEOPLE), 5)


if __name__ == "__main__":
    unittest.main()
