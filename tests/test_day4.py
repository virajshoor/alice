import unittest
from src.alice.slm.growth import accepts, expand, Model, Config
from src.alice.life import Life


class Learning(unittest.TestCase):
    def test_acceptance(self):
        self.assertTrue(accepts(3, 3, 3.02, .05))
        self.assertFalse(accepts(3, 3, 3.02, .001))
        self.assertFalse(accepts(3, 3, 3.09, 1))
        self.assertFalse(accepts(3, 3, 2.9, 0))
        self.assertFalse(accepts(3, 3, float("nan"), .1))

    def test_adolescent_width(self):
        m = Model(Config())
        before = m.loss([1, 2, 3])
        expand(m, 64)
        self.assertAlmostEqual(before, m.loss([1, 2, 3]), places=12)
