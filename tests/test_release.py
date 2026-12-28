import io
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from src.alice import __version__, cli
from src.alice.life import Life
from src.alice.conversation import Conversation, REFUSAL
from src.alice.language import AliceLanguageCore


class Release(unittest.TestCase):
    def test_release_smoke(self):
        self.assertEqual(__version__, "1.0.0")
        with TemporaryDirectory() as d:
            path = d+"/save.json"
            out = io.StringIO()
            with patch("sys.argv", ["alice", "--state", path, "--strict"]), patch(
                    "builtins.input", side_effect=["/help", "/look", "/step", "must", "must",
                                                  "must", "/sleep", "/quit"]), patch("sys.stdout", out):
                cli.main()
            self.assertIn(REFUSAL, out.getvalue())
            life = Life.load(path)
            self.assertTrue(life.mind.strict)
            self.assertTrue(life.mind.ended)
            with patch.object(AliceLanguageCore, "respond", side_effect=AssertionError):
                c = Conversation(life.mind, AliceLanguageCore(life.learning))
                self.assertIn("already", c.turn("what is your name?", "V"))
                self.assertIn("over", c.lesson("read", "please"))

    def test_grounding(self):
        life = Life()
        life.look()
        c = Conversation(life.mind)
        self.assertIn("room", c.turn("Where are you?", "V"))
        life.sleep(True)
        c.core = AliceLanguageCore(life.learning)
        self.assertIn("From state: I'm Alice", c.turn("Who are you?", "V"))
        life.learning["stage"] = 1
        self.assertIn("Reading exercise", c.turn("hi", "V"))
