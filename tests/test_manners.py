import unittest
from copy import deepcopy
from src.alice.manners import choose, exchange, explain, RULES
from src.alice.life import Life
from src.alice.social import encounter


class Manners(unittest.TestCase):
    def test_feedback(self):
        life = Life()
        m = life.mind
        m.strict = True
        r = life.world.residents["Sol"]
        r["trust"] = .9
        m.boredom = 1
        self.assertEqual(choose(m, "Sol", "market"), ("market", "slip"))
        exchange(m, r, "Sol", "market", "slip")
        self.assertLess(r["trust"], .7)
        self.assertIn("no invitation", encounter(life.world, "Sol"))
        self.assertFalse(r["shared"])
        self.assertIn("waited longer", explain(m, "Sol", "market"))
        self.assertIn("can say no", m.exchanges[-1]["guidance"])
        m.drives.rest.level = 1
        before = deepcopy(life)
        self.assertEqual(choose(m, "Sol", "market")[1], "decline")
        exchange(m, r, "Sol", "market", "decline")
        self.assertEqual(life, before)
        m.drives.rest.level = 0
        self.assertEqual(choose(m, "Sol", "market"), ("market", "repair"))
        line, _ = exchange(m, r, "Sol", "market", "repair")
        self.assertIn("sorry", line)
        self.assertFalse(r["closed"])
        self.assertIn("we chose", encounter(life.world, "Sol"))
        for context in RULES:
            _, reply = exchange(m, r, "Sol", context, "kind")
            self.assertIn("considerate", reply)
            self.assertIn("because", explain(m, "Sol", context))
        self.assertNotIn("because", explain(m, "Jun", "table"))
        self.assertEqual(choose(m, "Sol", "market")[1], "kind")
