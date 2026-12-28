import unittest
from src.alice.life import Life
from src.alice.reasoning import plan, trials, listen, predict, witness, effects
from src.alice.world import NAMES


class Reasoning(unittest.TestCase):
    def test_perspective(self):
        self.assertTrue(all(r["passed"] for r in trials(NAMES)))
        m = Life().mind
        witness(m.models, "Mira", "book", "garden")
        self.assertIsNone(predict(m.models, "Jun", "book"))
        self.assertIn("space", listen(m, "Mira", "we disagreed"))
        self.assertIn("slowly", listen(m, "Mira", "hello"))
        self.assertIn("company", listen(m, "Jun", "hello"))

    def test_replan(self):
        life = Life()
        life.step("pick")
        life.step("walk")
        view = life.look()
        task = plan(life.mind, view, life.projects)
        self.assertEqual(task["stop"], "2,0")
        life.advance(4)
        plan(life.mind, life.look(), life.projects)
        self.assertGreater(task["replans"], 0)
        life.step("walk")
        life.step("give")
        self.assertTrue(task["done"])
        self.assertGreaterEqual(len(task["steps"]), 4)
        self.assertEqual(life.mind.causes[-1]["effect"], "spent item")
        self.assertEqual(life.mind.causes[-1]["explanation"], "spent item")
        life.sleep()
        self.assertIn("still have", life.mind.alternatives[-1]["line"])
