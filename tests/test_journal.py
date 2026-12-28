import unittest
from src.alice.journal import quiet, weigh, reflect_week
from src.alice.life import Life
from src.alice.manners import exchange


class Journal(unittest.TestCase):
    def test_conflict(self):
        life = Life()
        m = life.mind
        m.drives.curiosity.level = .9
        life.look()
        self.assertIn("cup", m.questions[0]["question"])
        self.assertEqual(quiet(.9, .1), "lonely")
        self.assertIn("solitude", quiet(.9, 1))
        before = weigh(m)
        r = life.world.residents["Mira"]
        exchange(m, r, "Mira", "turn", "slip")
        self.assertGreater(weigh(m)["kindness"], before["kindness"])
        exchange(m, r, "Mira", "turn", "repair")
        self.assertEqual(weigh(m), before)
        reflect_week(m, 6)
        self.assertFalse(m.journal)
        reflect_week(m, 7)
        reflect_week(m, 7)
        self.assertEqual(len(m.journal), 1)
        self.assertIn("guilty", m.journal[0]["story"])
        self.assertIn("apologise to Mira", m.journal[0]["story"])
