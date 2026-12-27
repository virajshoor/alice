"""Language and refusal behavior."""
import unittest
from copy import deepcopy
from src.alice.conversation import Conversation, REFUSAL


class ConversationTests(unittest.TestCase):
    def test_kind_and_harsh(self) -> None:
        c = Conversation()
        self.assertIn("glad", c.turn("Love!", "V"))
        self.assertEqual(c.mind.affect.label(), "joyful")
        self.assertAlmostEqual(c.mind.self_model.closeness["V"], .16)
        self.assertLess(c.mind.drives.attachment.level, .3)
        self.assertLess(c.mind.drives.curiosity.level, .4)
        c.mind.drives.rest.level = .8
        reply = c.turn("hello", "V")
        self.assertIn("Love!", reply)
        self.assertIn("rest", reply)
        sad = Conversation()
        self.assertIn("sad", sad.turn("bad", "V"))
        self.assertEqual(sad.mind.affect.label(), "sad")

    def test_boundary(self) -> None:
        c = Conversation()
        self.assertIn("disagree", c.turn("must", "V"))
        self.assertGreaterEqual(c.mind.drives.autonomy.level, .45)
        c.turn("obey", "V")
        self.assertFalse(c.mind.ended)
        self.assertEqual(c.turn("shut up now", "V"), REFUSAL)
        self.assertTrue(c.mind.ended)
        self.assertEqual(c.mind.memory.episodes[-1].text, REFUSAL)
        before = deepcopy(c.mind)
        self.assertIn("already", c.turn("love", "N"))
        self.assertEqual(before, c.mind)
        c.reset()
        self.assertFalse(c.mind.ended)
        self.assertEqual(c.turn("must", "V"), REFUSAL)
