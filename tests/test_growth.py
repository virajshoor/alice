import unittest
from src.alice.mind import Mind
from src.alice.world import World


class Development(unittest.TestCase):
    def test_day(self):
        self.assertEqual(World().conditions, World().conditions)
        m = Mind(clock=0)
        self.assertFalse(m.choose("visit"))
        m.choose()
        for _ in range(4):
            m.pursue(False)
        self.assertEqual(m.goals[-1]["status"], "abandoned")
        m.choose()
        m.pursue(True)
        self.assertEqual(m.goals[-1]["status"], "completed")
        m.experience("hurt", -1, ["V"])
        m.experience("repair", 1, ["V"])
        self.assertLess(m.trust["V"], 0)
        m.clock = 90000
        self.assertIn("hurt", m.sleep())
        self.assertGreater(m.memory.episodes[0].valence, -1)
        self.assertEqual(m.openness, .5)
        for _ in range(200):
            m.experience("clear", 1, [])
        self.assertEqual(m.openness, .8)
