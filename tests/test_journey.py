import unittest
from tempfile import TemporaryDirectory
from src.alice.life import Life
from src.alice.social import tier, encounter


class Travel(unittest.TestCase):
    def test_travel(self):
        life = Life()
        life.body.x, life.body.y = 8, 5
        self.assertFalse(life.journey.start(2, True, 1))
        life.learning["stage"] = 3
        life.step()
        self.assertEqual(life.look()["location"], "river")
        with TemporaryDirectory() as d:
            life.save(d+"/state")
            copy = Life.load(d+"/state")
        self.assertEqual(copy, life)
        for day in range(3):
            for _ in range(15 if day == 0 else 16):
                self.assertEqual(copy.step(), life.step())
            copy.sleep()
            life.sleep()
        self.assertEqual(copy, life)
        self.assertEqual(life.journey.visits, [dict(depart=1, arrive=1, **{"return":3})])
        self.assertEqual(life.journey.location, "home")
        self.assertEqual(len(life.journey.milestones), 4)
        self.assertEqual(life.lived_hours, 72)

    def test_trust(self):
        life = Life()
        r = life.world.residents["Mira"]
        self.assertEqual(tier(r["trust"]), "neighbour")
        for _ in range(25):
            encounter(life.world, "Mira", "bud")
        self.assertLess(r["trust"], 1.)
        self.assertEqual(tier(r["trust"]), "confidant")
        life.advance(24*25)
        self.assertEqual(tier(r["trust"]), "friend")
