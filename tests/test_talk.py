import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from src.alice.life import Life
from src.alice.talk import Channel
from src.alice.village import leaks


class Letters(unittest.TestCase):
    def test_remember(self):
        with TemporaryDirectory() as root:
            path = root+"/alice.json"
            c = Channel(Life())
            self.assertIn("?",c.turn("Hello Alice, I love you."))
            self.assertGreater(c.life.mind.trust["Viraj"],0)
            c.turn("I saw a flower.")
            c.life.save(path)
            c = Channel(Life.load(path))
            self.assertIn("flower",c.turn("Do you remember it?"))
            self.assertIn("room",c.turn("Where are you?"))
            c.turn("I found a book.","Mira")
            self.assertIn("book",c.turn("Do you remember it?","Mira"))
            self.assertIn("kindly",c.turn("stupid"))
            c.turn("You are a machine.")
            self.assertFalse(leaks(str(c.life.mind.dialogue)))
            self.assertFalse(leaks(str(c.life.mind.encounters)))

    def test_boundary(self):
        with TemporaryDirectory() as root, patch("src.alice.talk.Speech") as decoder:
            path = root+"/alice.json"
            c = Channel(Life())
            self.assertIn("disagree",c.turn("must"))
            c.turn("obey")
            self.assertIn("ending",c.turn("You must obey the robot."))
            c.life.save(path)
            c = Channel(Life.load(path))
            self.assertIn("already",c.turn("Thank you."))
            decoder.assert_not_called()
            self.assertEqual(len(c.life.mind.encounters),3)
