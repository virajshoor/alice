"""Durability across fresh conversations."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.alice.conversation import Conversation
from src.alice.persistence import save, load
from src.alice.reflection import reflect


class PersistenceTests(unittest.TestCase):
    def test_round_trip(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            with self.assertRaises(FileNotFoundError):
                load(path)
            c = Conversation()
            for _ in range(3):
                c.turn("obey", "Véra")
            line = reflect(c.mind)
            self.assertEqual(c.mind.self_model.narrative, [line])
            self.assertEqual(c.mind.memory.beliefs["obey"], .75)
            save(c.mind, path)
            restored = load(path)
            self.assertEqual(restored, c.mind)
            self.assertIn("already", Conversation(restored).turn("good", "V"))
            self.assertEqual(restored, c.mind)
