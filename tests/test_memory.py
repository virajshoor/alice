"""Recall ranking and consolidation."""
import unittest
from src.alice.memory import Episode, Memory


class MemoryTests(unittest.TestCase):
    def test_rank(self) -> None:
        now = 14*86400
        old = Episode("river", .49, [], 0)
        new = Episode("river", 0, [], now)
        strong = Episode("storm", -.8, [], now)
        memory = Memory([old, new, strong, Episode("sand", .7, [], now)])
        self.assertEqual(memory.recall("river", now=now), [new, old, strong])
        old.valence = .51
        self.assertEqual(memory.recall("river", 1, now), [old])
        self.assertEqual(memory.recall("wind", now=now), [strong])

    def test_themes(self) -> None:
        memory = Memory([Episode(t, 0, []) for t in ["Free free", "free", "rain"]])
        self.assertEqual(memory.consolidate(), {})
        memory.episodes.append(Episode("free", 0, []))
        self.assertEqual(memory.consolidate(3), {"free": .75})
