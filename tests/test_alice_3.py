import ast
import json
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from src.alice.audit import Audit, CheckedWorld
from src.alice.cognition import unscripted_eval
from src.alice.life import Life
from src.alice.slm.backend import ArrayBackend, backend_info
from src.alice.slm.hippocampus import unified_lm_eval
from src.alice.talk import Channel
from src.alice.village import leaks
from src.alice.village_life import novelty_eval


class TestAlice3(unittest.TestCase):
    def round_trip(self, life):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            life.save(path)
            return Life.load(path)

    def test_backend_and_unified_lm(self):
        info = backend_info()
        self.assertIn(info["active"], ("numpy", "mlx"))
        self.assertEqual(info["mlx_available"], info["active"] == "mlx")
        self.assertTrue(info["numpy_version"])
        self.assertEqual(info["deterministic_fallback"], "numpy")
        backend = ArrayBackend("numpy")
        for _ in range(2):
            self.assertEqual(backend.matmul([[2, 3]], [[4], [5]]).tolist(), [[23]])
        result = unified_lm_eval(seed=0)
        self.assertGreater(result["qa_after"], result["qa_before"])
        self.assertEqual(result["leaks"], 0)
        self.assertIs(result["rollback"], True)

    def test_live_view(self):
        state = Channel(Life(), live=False).live_state()
        view = state["view_25d"]
        self.assertTrue(view["ascii"].strip())
        self.assertTrue(view["svg"].startswith("<svg") and view["svg"].endswith("</svg>"))
        self.assertEqual(ElementTree.fromstring(view["svg"]).tag.split("}")[-1], "svg")
        self.assertIsInstance(state["embodiment"], dict)
        for key in ("gaze_angle", "attention", "current_plan"):
            self.assertIn(key, state["embodiment"])

    def test_channel_events(self):
        life = Life()
        channel = Channel(life, live=False)
        self.assertFalse(leaks(channel.turn("Hello Alice")))
        bindings = life.mind.bindings
        before = len(bindings)
        with self.subTest(event="touch"):
            touch = channel.touch(source="Viraj", kind="held")
            self.assertFalse(leaks(touch["spoken"]))
            self.assertEqual(touch["attention"]["source"], "Viraj")
            self.assertGreater(len(bindings), before)
        gaze = channel.embodiment.gaze_angle
        before = len(bindings)
        sound = channel.hear_event(source="river", bearing_deg=40.0)
        self.assertEqual(sound["attention"]["source"], "river")
        self.assertNotEqual(sound["gaze_angle"], gaze)
        self.assertGreater(len(bindings), before)
        self.assertFalse(leaks(channel.live_state()["embodiment"]["spoken_tail"]))

    def test_background_loop(self):
        channel = Channel(Life(), live=True)
        try:
            start = channel.embodiment.now_ms
            time.sleep(0.05)
        finally:
            channel.stop_live()
        self.assertGreater(channel.embodiment.now_ms, start)

    def test_learned_cognition(self):
        life = Life()
        for _ in range(6):
            life.step()
        contexts = life.cognition_state["world"]["contexts"]
        self.assertTrue(contexts)
        restored = self.round_trip(life)
        self.assertEqual(restored.world_predictor().to_dict(), life.world_predictor().to_dict())
        self.assertEqual(restored.social_predictor().to_dict(), life.social_predictor().to_dict())
        action, place, weather, band = json.loads(next(iter(contexts)))
        familiar = dict(action=action, place=place, weather=weather, energy=band * 5)
        novel = dict(action="walk", place="brook")
        goal = restored.curiosity_goal([familiar, novel])
        self.assertEqual(goal["place"], novel["place"])
        self.assertTrue(goal["reason"].strip())
        self.assertFalse(leaks(goal["reason"]))

    def test_unscripted(self):
        result = unscripted_eval(seed=0)
        for key in ("error_reduced", "unseen_social_adapted", "delayed_apology_handled",
                    "ambiguous_handled", "curiosity_chose_novel"):
            self.assertIs(result[key], True, key)
        self.assertEqual(result["leak_hits"], 0)

    def test_village_chronicle(self):
        life = Life(world=CheckedWorld())
        audit = life.world.audit = Audit()
        for _ in range(3):
            day = life.chronicle_state["day"]
            for _ in range(3):
                life.sleep()
                audit.action(life)
            self.assertGreater(life.chronicle_state["day"], day)
            self.assertFalse(audit.errors)
        item = ("Painted pebble", "the square", "Warm by the lantern.")
        life.place_artefact(*item)
        saved = self.round_trip(life).chronicle().artefacts
        self.assertIn(item, [(a["name"], a["place"], a["note"]) for a in saved])

    def test_late_novelty(self):
        result = novelty_eval(days=90)
        self.assertGreaterEqual(result["late_novel_50_90"], 15)
        self.assertEqual(result["leak_hits"], 0)

    def test_founding_rule(self):
        root = Path(__file__).resolve().parents[1] / "src" / "alice"
        for path in root.rglob("*.py"):
            with self.subTest(file=path.relative_to(root)):
                source = path.read_text(encoding="utf-8")
                self.assertNotRegex(source, r"\bshell\s*=\s*True\b|(?<![\w.])eval\s*\(")
                if root / "slm" in path.parents:
                    continue
                for node in ast.walk(ast.parse(source)):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            self.assertNotEqual(alias.name.split(".")[0], "numpy")
                    elif isinstance(node, ast.ImportFrom):
                        self.assertNotEqual((node.module or "").split(".")[0], "numpy")
