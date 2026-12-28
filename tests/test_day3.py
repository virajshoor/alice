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
