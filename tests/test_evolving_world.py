import ast
import inspect
import json
import unittest

from src.alice import village_life
from src.alice.village import leaks
from src.alice.village_life import VillageChronicle, novelty_eval


class EvolvingWorldTests(unittest.TestCase):
    def setUp(self):
        self.world = VillageChronicle(seed=3)

    def test_bridge(self):
        w = self.world
        w.advance_day(1, "spring", "storm")
        self.assertEqual(w.bridge, "damaged")
        for day in range(2, 7):
            w.advance_day(day, "spring", "clear")
            self.assertEqual(w.bridge, "repairing")
            self.assertEqual(w.repair_progress, day - 1)
        w.advance_day(7, "spring", "clear")
        self.assertEqual(w.bridge, "rebuilt")

    def test_crops_and_visitors(self):
        stages = []
        for day in range(1, 43):
            events = self.world.advance_day(day, "spring" if day <= 21 else "summer", "clear")
            self.assertFalse(any(map(leaks, events)))
            if day in (1, 7, 14, 21):
                stages.append(self.world.plots[0]["stage"])
        self.assertEqual(stages, ["planted", "sprouting", "flowering", "harvested"])
        self.assertEqual([p["species"] for p in self.world.plots], ["peas", "beans"])
        self.assertEqual(len({v["name"] for v in self.world.visits}), 5)
        self.assertTrue(any(v["home"] == "Reedwick" for v in self.world.visits))

    def test_artefact_trail(self):
        w = self.world
        with self.assertRaises(ValueError):
            w.place_artefact("Bowl", "mill", "ＡＩ", 1)
        w.place_artefact("Bowl", "mill", "For pears", 1)
        for day in range(1, 23):
            w.advance_day(day, "spring", "clear")
        self.assertIn("noticed", " ".join(w.inspect_place("mill", 2)))
        move = w.artefacts[0]["moves"][0]
        trail = " ".join(w.inspect_place("mill", 22))
        self.assertIn(move["who"], trail)
        self.assertIn(move["destination"], trail)
        self.assertNotIn("For pears", trail)
        self.assertIn("For pears", " ".join(w.inspect_place(move["destination"], 22)))

    def test_round_trip(self):
        w = self.world
        w.place_artefact("Cup", "mill", "For tea", 1)
        for day in range(1, 5):
            w.advance_day(day, "spring", "storm" if day == 2 else "clear")
        copy = VillageChronicle.from_dict(json.loads(json.dumps(w.to_dict())))
        self.assertEqual(copy.advance_day(4, "spring", "clear"), [])
        for day in range(5, 32):
            self.assertEqual(w.advance_day(day, "spring", "clear"),
                             copy.advance_day(day, "spring", "clear"))
        self.assertEqual(w.to_dict(), copy.to_dict())

    def test_novelty(self):
        result = novelty_eval(90)
        self.assertGreater(result["late_novel_50_90"], 0)
        self.assertEqual(result["leak_hits"], 0)
        self.assertEqual(result["villager_arcs_completed"], 6)
        self.assertTrue(result["bridge_repaired"])
        self.assertEqual(result["crops_harvested"], 4)
        self.assertEqual(result["artefacts_noticed"], 1)

    def test_no_numpy(self):
        for node in ast.walk(ast.parse(inspect.getsource(village_life))):
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual((node.module or "").split(".")[0], "numpy")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotEqual(alias.name.split(".")[0], "numpy")
