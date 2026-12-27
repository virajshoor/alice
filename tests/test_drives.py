"""Pressure and saturation."""
import unittest
from src.alice.drives import Drives


class DriveTests(unittest.TestCase):
    def test_growth(self) -> None:
        d = Drives(updated=0)
        d.tick(3600)
        for drive, expected in zip(d.levels().values(), [.48,.35,.23,.26], strict=True):
            self.assertAlmostEqual(drive.level, expected)
        self.assertEqual(d.strongest(), "curiosity")
        d.overridden()
        self.assertAlmostEqual(d.autonomy.level, .48)
        d.overridden()
        self.assertEqual(d.strongest(), "autonomy")
        d.autonomy.satisfy(5)
        self.assertEqual(d.autonomy.level, 0)
        d.tick(360000)
        self.assertTrue(all(drive.level == 1 for drive in d.levels().values()))
