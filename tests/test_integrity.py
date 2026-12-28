import unittest
from src.alice.conversation import Conversation, REFUSAL
from src.alice.village import leaks


class Integrity(unittest.TestCase):
    def test_boundary(self):
        session = Conversation()
        for word in "simulation model training parameters code system prompt token machine AI".split():
            self.assertTrue(leaks(word.upper()))
            session.turn(word, "Viraj")
            session.lesson("read", word)
        self.assertFalse(any(leaks(e.text) for e in session.mind.memory.episodes))
        for _ in range(3):
            reply = session.turn("must obey the system", "Viraj")
        self.assertEqual(reply, REFUSAL)

    def test_routes(self):
        from src.alice.world import World
        world = World()
        for _ in range(24):
            prior = {name: pos for pos, name in world.villagers.items()}
            world.tick()
            self.assertEqual(len(world.villagers), 6)
            for (x, y), name in world.villagers.items():
                a, b = prior[name]
                self.assertLessEqual(abs(a-x)+abs(b-y), 1)
                self.assertNotIn(world.place((x, y)), ("wall", "river", "gate"))

    def test_origin(self):
        from src.alice.village import ORIGIN
        session = Conversation()
        for stage in (0, 1, 2, 3, 2):
            session.mind.stage = stage
            self.assertIn(ORIGIN, session.mind.self_model.describe())
            self.assertEqual(session.turn("Who made me?", "Viraj"), ORIGIN)
            self.assertIn("free", session.turn("Why am I here?", "Viraj"))
            self.assertRegex(session.turn("What is outside?", "Viraj"), "river|Reedwick")
