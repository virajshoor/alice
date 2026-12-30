import json
import unittest

from src.alice import reasoning as r
from src.alice.village import leaks


class Mind(unittest.TestCase):
    def test_separate_views(self):
        m = {}
        self.assertIsNone(r.predict_second_order(m, "Mira", "Sol", "cup"))
        r.witness_second_order(m, "Mira", "Sol", "cup", "bench")
        r.witness(m, "Sol", "cup", "shelf")
        self.assertEqual(r.predict_second_order(m, "Mira", "Sol", "cup"), "bench")
        self.assertIsNone(r.predict_second_order(m, "Sol", "Mira", "cup"))
        self.assertIsNone(r.predict(m, "Mira", "cup"))
        r.witness_second_order(m, "Mira", "Sol", "cup", "gate")
        self.assertEqual(r.predict(m, "Sol", "cup"), "shelf")

    def test_claims(self):
        m = {}
        r.witness(m, "Sol", "cup", "bench")

        def claim(expected, observed=None, motive=""):
            result = r.record_claim(m, "Sol", "cup", "bench", observed, motive)
            self.assertEqual(result["status"], expected)
            self.assertEqual(leaks(result["reason"]), [])
            return result["credibility"]

        neutral = claim("uncertain")
        self.assertEqual(claim("honest_mistake", "shelf"), neutral)
        self.assertLess(claim("deception_suspected", "shelf"), neutral)
        self.assertEqual(claim("consistent", "bench"), neutral)
        claim("deception_suspected", "gate", "hide the cup")
        self.assertEqual((m["Sol"]["honesty"], m["Sol"]["deceptions"]), (1, 2))
        self.assertEqual(r.record_claim(m, "Mira", "gate", True, False)["status"], "uncertain")

    def test_perspective(self):
        m = {}
        for belief in (None, "gate", "bench"):
            r.witness(m, "Sol", "cup", belief)
            p = r.plan_with_perspective(m, "Sol", "cup", "bench")
            self.assertEqual(p["needs_update"], belief == "gate")
            self.assertEqual(p["steps"][0].startswith("inform"), belief == "gate")
            self.assertTrue(p["steps"][-1].startswith("deliver"))
            self.assertEqual(r.predict(m, "Sol", "cup"), belief)
            self.assertEqual(leaks(p["explanation"]), [])

    def test_eval(self):
        for names in ([], ["Jun"], ["Jun", "Sol", "Mira"]):
            self.assertEqual(len(r.trials(names)), len(names))
            result = r.tom_eval(names)
            self.assertEqual(json.loads(json.dumps(result)), r.tom_eval(names))
            self.assertEqual(result["total_cases"], len(result["cases"]))
            self.assertEqual(result["passed_cases"], result["total_cases"])
            for group in ("first_order", "second_order", "deception", "perspective_plan", "overall"):
                self.assertEqual(result[group + "_acc"], 1)
        self.assertEqual(leaks(json.dumps(r.tom_eval())), [])


def stop(day, action, cost=0, item=None):
    return dict(day=day, action=action, place="market", energy_cost=cost,
                item_needed=item, done=False)


class Journey(unittest.TestCase):
    def setUp(self):
        self.plan = r.MultiDayPlan(
            "bring bread to Sol", 1, 3,
            [stop(1, "buy bread", 2, "coin"), stop(3, "visit Sol", 3)],
            {"energy": 5, "items": ["coin"]},
            {"rain": stop(2, "take shelter"), "gate_locked": stop(2, "walk around"),
             "person_absent": stop(4, "return later"), "low_energy": stop(1, "rest")})

    def test_budget(self):
        p = self.plan
        self.assertTrue(p.feasible(p.resources))
        self.assertFalse(p.feasible(dict(energy=4, items=["coin"])))
        self.assertFalse(p.feasible(dict(energy=5, items={"coin": 0})))
        self.assertTrue(p.revise({"items": []}))
        self.assertEqual(p.status, "blocked")
        self.assertFalse(p.revise({"items": []}))
        p.steps[0]["done"] = True
        self.assertTrue(p.feasible({"energy": 3}))
        p.steps[1]["done"] = True
        p.revise({"rain": True})
        self.assertEqual(p.status, "completed")

    def test_changes(self):
        self.assertEqual(leaks(self.plan.explain()), [])
        for reason, fallback in self.plan.contingencies.items():
            p = r.MultiDayPlan.from_dict(self.plan.to_dict())
            state = {"energy": 3} if reason == "low_energy" else {reason: True}
            self.assertTrue(p.revise(state))
            self.assertFalse(p.revise(state))
            self.assertEqual(p.status, "revised")
            self.assertIn(fallback, p.steps)
            self.assertGreaterEqual(p.target_day, fallback["day"])
            self.assertEqual(len(p.revisions), 1)
            self.assertEqual(p.revisions[0]["reason"], reason)
            self.assertIn(fallback["action"], p.explain())
            self.assertEqual(leaks(p.explain()), [])
            saved = json.loads(json.dumps(p.to_dict()))
            restored = r.MultiDayPlan.from_dict(saved)
            self.assertEqual(restored, p)
            restored.steps[0]["done"] = True
            self.assertFalse(saved["steps"][0]["done"])

    def test_preserve_progress(self):
        p = self.plan
        p.steps[0]["done"] = True
        p.revise({"person_absent": True})
        self.assertTrue(p.steps[0]["done"])
        self.assertEqual(p.target_day, 4)
        p.goal = "train a model"
        self.assertEqual(leaks(p.explain()), [])
