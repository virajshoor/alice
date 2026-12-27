import unittest
from tempfile import TemporaryDirectory
from src.alice.life import Life
from src.alice.senses import render


class Village(unittest.TestCase):
    def test_boundary(self):
        life = Life()
        life.world.objects["secret"] = [0, 2]
        view = life.look()
        self.assertNotIn("secret", str(life.mind))
        self.assertNotIn("0,2", view["seen"])
        self.assertFalse(view["heard"])
        self.assertIn("?", render(view))
        self.assertTrue(life.step("pick")[1])
        self.assertFalse(life.step("pick")[1])
        self.assertIn("failed", life.mind.memory.episodes[-2].text)
        life.step("turn")
        life.step("walk")
        self.assertEqual(life.body.energy, 11)
        self.assertIn("secret", str(life.mind.landmarks))
        self.assertIn("0,1", life.mind.route)
        life.step("rest")
        self.assertEqual(life.body.energy, 16)
        with TemporaryDirectory() as d:
            life.save(d+"/save")
            self.assertEqual(life, Life.load(d+"/save"))

    def test_hearing_and_darkness(self):
        life = Life()
        life.world.hour = 0
        life.body.x = 1
        view = life.look()
        self.assertIn("Mira", view["heard"])
        self.assertNotIn("0,0", view["seen"])
        life.body.x = 0
        self.assertNotIn("2,0", life.look()["seen"])
        life.body.energy = 0
        self.assertFalse(life.step("walk")[1])
        self.assertEqual(life.body.x, 0)
