import json
import unittest

from src.alice import social as s
from src.alice.village import leaks
from src.alice.world import World


class Relationships(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.r = self.world.residents["Mira"]

    def test_tiers_and_diminishing_gains(self):
        levels = ["guarded", "neighbour", "companion", "friend", "confidant", None]
        for i, trust in enumerate((-.1, 0, .25, .4, .7)):
            info = s.trust_tier_info(trust)
            self.assertEqual(info["tier"], levels[i])
            self.assertEqual(info["next_tier"], levels[i+1])
            self.assertAlmostEqual(info["headroom"], (0, .25, .4, .7, 1)[i]-trust)
        self.r["trust"] = .7
        previous = 1
        for _ in range(500):
            before = self.r["trust"]
            s.encounter(self.world, "Mira", "bud")
            gain = self.r["trust"] - before
            self.assertTrue(0 < gain < previous)
            previous = gain
        self.assertLess(self.r["trust"], 1)

    def test_confidence(self):
        w, r = self.world, self.r
        s.keep_secret(w, "Mira")
        s.share_secret(w, "Mira", "Sol", "fox")
        self.assertEqual(r["trust"], 0)
        r["trust"] = .7
        for key in ("closed", "tense", "absent"):
            r[key] = True
            self.assertFalse(s.can_confide(w, "Mira"))
            r[key] = False
        self.assertTrue(s.can_confide(w, "Mira"))
        s.encounter(w, "Mira")
        self.assertTrue(r["told"])
        before = r["trust"]
        s.share_secret(w, "Mira", "Mira", "fox")
        self.assertEqual(r["trust"], before)
        s.keep_secret(w, "Mira")
        self.assertEqual(r["secrets_kept"], 1)
        self.assertGreater(r["trust"], before)
        s.share_secret(w, "Mira", "Sol", "fox")
        self.assertEqual(r["betrayals"], 1)
        self.assertLess(r["trust"], before-.3)
        self.assertIn("Sol", r["notes"][-1][1])
        self.assertIn("fox", w.residents["Sol"]["notes"][-1][1])

    def test_voluntary_repair(self):
        replies = set()
        for name, r in self.world.residents.items():
            r.update(conflicts=3, tense=True, trust=-.2)
            replies.add(s.apologise(self.world, name, "I spoke too soon."))
            self.assertFalse(r["tense"])
            self.assertTrue(-.2 < r["trust"] < 0)
            self.assertEqual(r["repair_log"][0][1], "I spoke too soon.")
            s.apologise(self.world, name)
            self.assertEqual(r["repairs"], 2)
        self.assertEqual(len(replies), 6)

    def test_gifts(self):
        meanings = set()
        for name, (_, item, _, _) in s.PROFILES.items():
            gift = s.gift_meaning(name, item+"#2")
            other = s.gift_meaning(name, "book")
            self.assertTrue(gift["liked"])
            self.assertFalse(other["liked"])
            self.assertGreater(gift["resonance"], other["resonance"])
            meanings.add(gift["meaning"])
        self.assertEqual(len(meanings), 6)

    def test_absence(self):
        w, r = self.world, self.r
        s.mark_absent(w, "Mira")
        self.assertEqual(r["absent_since"], w.hour)
        s.encounter(w, "Mira", "bud")
        self.assertFalse(r["gifts"])
        distant = s.feel_absence(w, "Mira", 48)
        r["trust"] = .8
        close = s.feel_absence(w, "Mira", 48)
        self.assertGreater(close["intensity"], distant["intensity"])
        self.assertGreater(close["intensity"], s.feel_absence(w, "Mira", 1)["intensity"])
        w.hour += 48
        self.assertIn("Mira", s.return_resident(w, "Mira"))
        self.assertFalse(r["absent"])
        warmth = r["trust"]
        self.assertTrue(.8 < warmth < .85)
        s.return_resident(w, "Mira")
        self.assertEqual(r["trust"], warmth)

    def test_private_words(self):
        self.r["told"] = True
        s.share_secret(self.world, "Mira", "Sol", "software")
        s.apologise(self.world, "Mira", "computer")
        s.mark_absent(self.world, "Jun", "model")
        self.assertFalse(leaks(str(self.world.residents)))

    def test_evaluation(self):
        for seed in (0, 1, 42):
            summary = s.relationship_eval(seed)
            self.assertEqual(summary, json.loads(json.dumps(s.relationship_eval(seed))))
            self.assertFalse(summary["leaks"])
            self.assertLess(summary["max_trust"], .99)
            for key in ("distinct_profiles", "distinct_responses", "distinct_trajectories"):
                self.assertEqual(summary[key], 6)
            self.assertEqual(set(summary["residents"]), set(s.PROFILES))
            for result in summary["residents"].values():
                self.assertTrue(result["told"])
                self.assertEqual((result["conflicts"], result["repairs"]), (1, 1))
                self.assertLess(result["shared_trust"], result["trajectory"][-1]-.3)
