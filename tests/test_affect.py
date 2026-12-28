"""Signed impulses and two decay clocks."""
import unittest
from src.alice.affect import Affect
from src.alice.mind import Mind


class AffectTests(unittest.TestCase):
    def test_decay(self) -> None:
        a = Affect(updated=0)
        a.appraise(-.8, .5)
        self.assertAlmostEqual(a.valence, -.3)
        self.assertEqual(a.arousal, .4)
        a.tick(1800)
        self.assertAlmostEqual(a.valence, -.1)
        self.assertAlmostEqual(a.arousal, .2)
        a.tick(21600)
        self.assertAlmostEqual(a.mood, .08)
        a.appraise(5, 1)
        self.assertEqual((a.valence, a.arousal), (1, 1))
        a.appraise(-5, 1)
        self.assertEqual(a.valence, -1)

    def test_labels(self) -> None:
        for v, a, label in [(.8,.6,"joyful"), (.5,.1,"content"), (-1,1,"distressed"),
                            (-.5,.2,"sad"), (0,.7,"alert"), (0,-.5,"sleepy"), (0,0,"calm")]:
            self.assertEqual(Affect(v, a).label(), label)

    def test_damage(self) -> None:
        mind = Mind()
        mind.damage_signal("overload")
        self.assertLess(mind.affect.valence, 0)
        self.assertEqual(mind.memory.episodes[0].text, "damage: overload")
