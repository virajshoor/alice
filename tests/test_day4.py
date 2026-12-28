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


class Village(unittest.TestCase):
    def test_gate(self):
        life = Life()
        b = life.body
        b.x, b.y = 8, 10
        b.bag.extend(["book", "scroll"])
        self.assertFalse(b.act("unlock", life.world, 2))
        self.assertTrue(b.act("read", life.world))
        self.assertTrue(b.act("read", life.world))
        self.assertFalse(b.act("unlock", life.world, 1))
        self.assertFalse(b.act("walk", life.world))
        self.assertNotIn("10,10", life.look()["seen"])
        self.assertTrue(b.act("unlock", life.world, 2))
        self.assertTrue(b.act("walk", life.world))

    def test_seasons(self):
        life = Life()
        life.advance(1)
        first = set(life.world.expiry)
        self.assertTrue(any(k.startswith("bud") for k in first))
        self.assertFalse(first.intersection(life.look()["touch"]))
        life.advance(22*24)
        self.assertFalse(first.intersection(life.world.objects))
        berry = next(k for k in life.world.objects if k.startswith("berry"))
        life.body.bag.append(berry)
        self.assertTrue(life.step("eat")[1])
        life.body.bag.append("pine#1")
        self.assertFalse(life.step("warm")[1])

    def test_disagreement_repair_and_secret(self):
        from src.alice.social import encounter
        world = Life().world
        encounter(world, "Jun")
        encounter(world, "Jun", "shell")
        self.assertIn("disagreed", encounter(world, "Jun"))
        r = world.residents["Jun"]
        low = r["trust"]
        self.assertIn("reconciled", encounter(world, "Jun"))
        self.assertGreater(r["trust"], low)
        self.assertFalse(r["told"])
        for _ in range(3):
            encounter(world, "Jun", "cup")
        self.assertIn("confided", encounter(world, "Jun"))
        self.assertTrue(r["shared"] and r["sent"])


class Interior(unittest.TestCase):
    def test_history(self):
        life = Life()
        m = life.mind
        m.revise("gate", False)
        m.revise("gate", True)
        self.assertEqual(m.revisions[-1]["before"], False)
        self.assertEqual(m.revisions[-1]["after"], True)
        life.body.facing = 2
        life.look()
        for _ in range(10):
            life.step("rest")
        self.assertGreater(m.boredom, .6)
        life.world.objects["visitor"] = [0, 0]
        life.look()
        self.assertEqual(m.boredom, 0.)
        m.experience("the lake", .95, [])
        m.experience("the stars", .9, [])
        line = life.sleep()
        self.assertIn("the lake", line)
        self.assertIn("the stars", line)
        self.assertGreater(m.favourites()["place"]["count"], 0)

    def test_private_restart(self):
        from tempfile import TemporaryDirectory
        life = Life()
        for _ in range(55):
            life.step()
        life.sleep()
        life.mind.ended = True
        with TemporaryDirectory() as d:
            life.save(d+"/state")
            copy = Life.load(d+"/state")
        self.assertEqual(life, copy)
        self.assertTrue(copy.mind.ended)
        self.assertEqual(life.step(), copy.step())
        self.assertEqual(life, copy)
