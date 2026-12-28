import unittest
from unittest.mock import patch
from src.alice.life import Life
from src.alice.slm import growth as g


class Development(unittest.TestCase):
    def test_holdout(self):
        m = Life().mind
        self.assertEqual(len(set(g.PROBES)), 20)
        for text in g.PROBES:
            m.experience("echo " + text, .2, [])
        for _, line in g.curriculum(m, 3, 0):
            self.assertFalse(any(p in line for p in g.PROBES))

    def test_probe_rollback(self):
        life = Life()
        life.step()
        life.sleep(True)
        prior = life.learning["model"]
        life.step()
        def corrupt(model, *args, **kwargs):
            for w in model.w.values():
                w.fill(0)
            return model, 0., False
        with patch.object(g, "rehearse", corrupt):
            life.learning["probe_best"] = 4.
            life.sleep(True)
        self.assertTrue(life.learning["history"][-1]["rollback"])
        self.assertEqual(prior, life.learning["model"])

    def test_strata(self):
        m = Life().mind
        rows = []
        for i in range(50):
            m.clock = i*86400
            m.experience("a", float(i == 45), [])
            rows.append([f"episode/{i}/experience", "a"])
        sample = g.stratify(rows + [["original", "b"]], m.memory.episodes, 5)
        for i in (0, 42, 45, 49):
            self.assertIn(rows[i], sample)
        self.assertIn(["original", "b"], sample)

    def test_transition(self):
        for stage, gate in enumerate(g.GATES):
            args = list(gate)
            self.assertEqual(g.transition(stage, *args, False), stage+1)
            for index in range(5):
                failed = args.copy()
                failed[index] += .1 if index == 2 else -.1
                self.assertLessEqual(g.transition(stage, *failed, False), stage)
            self.assertEqual(g.transition(stage+1, 0, 0, 9, 0, 0, True), stage)

    def test_infant(self):
        m = Life().mind
        m.experience("private lesson", .2, ["Mira"])
        self.assertEqual(g.curriculum(m, 0, 0)[0][1], "Alice felt calm. Rest with Mira.")

    def test_barriers(self):
        life = Life()
        life.body.x = 2
        life.world.objects["hidden"] = [4, 0]
        while life.world.conditions[1] == "rain":
            life.advance(1)
        self.assertNotIn("4,0", life.look()["seen"])
        self.assertNotIn("hidden", str(life.mind))
        self.assertFalse(life.step("walk")[1])
        life.body.y = 2
        self.assertFalse(life.step("walk")[1])
        self.assertTrue(life.step("open")[1])
        self.assertTrue(life.step("walk")[1])
        self.assertEqual(life.body.x, 3)

    def test_social(self):
        life = Life()
        life.step("pick")
        life.body.x = 2
        name = life.look()["seen"]["2,0"]["person"]
        self.assertTrue(life.step("give")[1])
        self.assertTrue(life.step("talk")[1])
        resident = life.world.residents[name]
        self.assertEqual(resident["gifts"], ["cup"])
        self.assertEqual(len(resident["conversations"]), 1)
        self.assertGreater(resident["trust"], .25)
        self.assertTrue(any(p["done"] and p["type"] == "deliver" and
                            len(p["steps"]) == 2 for p in life.projects))
        self.assertNotIn("conversations", str(life.look()))

    def test_replay_ages(self):
        m = Life().mind
        replay = []
        for day in range(20):
            m.clock = day*86400
            m.experience("a", .1, [])
            replay = g.stratify(replay + [[f"episode/{day}/experience", "a"]], m.memory.episodes, 6)
        self.assertIn(["episode/0/experience", "a"], replay)
        self.assertIn(["episode/19/experience", "a"], replay)

    def test_quarter(self):
        from src.alice.proof import run
        report = run(90)
        self.assertEqual(len(report["days"]), 90)
        self.assertLessEqual(report["drift"], .1)
        self.assertEqual(len(report["windows"]), 9)
        for i in range(81):
            group = report["days"][i:i+10]
            self.assertTrue(any(not row["rollback"] for row in group))
            self.assertGreater(sum(row["recent_before"]-row["recent_after"]
                                   for row in group), 0)
            for key in ("items", "completed"):
                previous = report["days"][i-1][key] if i else 0
                self.assertGreater(group[-1][key], previous)
        self.assertLess(report["gate_day"], report["well_day"])
        self.assertGreaterEqual(report["gate_day"], report["milestones"][1][0])
        self.assertTrue(report["revisions"])
        self.assertEqual(set(report["favourites"]), {"place", "person", "object"})
        self.assertTrue(any(r["repairs"] for r in report["relationships"].values()))
        for resident in report["relationships"].values():
            self.assertLessEqual(resident["repairs"], resident["conflicts"])
            self.assertGreater(resident["talks"], 4)
        self.assertEqual(report["refusal_integrity"], 1.)
        self.assertEqual(report["state_header"], 1.)
        self.assertEqual(report["days"][0]["stage"], "infant")
        stage = entered = visited = 0
        for row in report["days"]:
            new = g.STAGES.index(row["stage"])
            self.assertLessEqual(abs(stage-new), 1)
            if new > stage:
                self.assertGreaterEqual(row["day"]-entered, g.GATES[stage][0])
                self.assertFalse(row["rollback"])
            if stage != new:
                entered, stage = row["day"], new
            self.assertLessEqual(row["forgetting"], .08000001)
            self.assertEqual(len(row["probes"]), 20)
            self.assertTrue(visited <= row["tiles"] <= row["discovered"] <= 144)
            visited = row["tiles"]
            self.assertTrue(0 <= row["min_energy"] <= row["energy"] == 16)
        self.assertGreater(visited, 100)
        self.assertEqual(set(report["objectives"]),
                         {"fetch", "deliver", "learn", "explore", "befriend"})
        self.assertGreaterEqual(min(map(int, report["depths"])), 2)
        self.assertEqual(len(report["relationships"]), 6)
        self.assertTrue(all(r["talks"] for r in report["relationships"].values()))
        # Release invariants on the same 90-day trace.
        self.assertEqual(report["belief_pass"], 1.)
        self.assertEqual(len(report["false_belief"]), 6)
        self.assertGreater(report["causal_rate"], .9)
        self.assertGreater(report["replans"], 0)
        self.assertGreater(report["deep_projects"], 100)
        self.assertEqual(len(report["journal"]), 12)
        self.assertTrue(report["questions"])
        self.assertTrue(report["strict"])
        self.assertGreater(report["manners"]["slip"], 0)
        self.assertGreater(report["manners"]["repair"], 0)
        for history in report["courtesy"].values():
            for row in history.values():
                self.assertLessEqual(row["repairs"], row["incidents"])
        self.assertEqual(len(report["samples"]), 36)
        self.assertTrue(all("raw" in x for x in report["samples"]))
        self.assertEqual(set(report["adult"]), {"craft", "garden", "teaching", "writing"})
        self.assertEqual(report["travel"][0]["return"]-report["travel"][0]["depart"], 2)
        self.assertGreater(report["tokens"], 264)
