import ast
import inspect
import json
import unittest

from src.alice import cognition
from src.alice.cognition import EpistemicCuriosity, SocialPredictor, WorldPredictor, unscripted_eval
from src.alice.village import leaks


class LearnedCognitionTests(unittest.TestCase):
    def test_world_learning_and_persistence(self):
        world = WorldPredictor()
        first = world.observe("eat", "home", "full", {"energy": 2})
        self.assertEqual(first["predicted"]["visits"], 0)
        world.observe("eat", "home", "full", {"energy": 4})
        last = world.observe("eat", "home", "full", {"energy": 3})
        self.assertLess(last["error"], first["error"])
        saved = WorldPredictor.from_dict(json.loads(json.dumps(world.to_dict())))
        self.assertEqual(saved.mean_error(), world.mean_error())
        self.assertEqual(saved.mean_error(1), 0)
        prediction = saved.predict("eat", "home")
        self.assertEqual(prediction["expected_delta"], {"energy": 3})
        self.assertEqual(prediction["expected_outcome"], "full")
        self.assertEqual(prediction["visits"], 3)
        self.assertEqual(saved.predict("eat", "home", weather="rain")["visits"], 0)
        self.assertEqual(saved.predict("eat", "home", energy=2)["visits"], 0)

    def test_social_adaptation(self):
        social = SocialPredictor()
        gift = dict(resident="Nell", act="give", mood=-0.8, item="pear")
        social.observe(**gift, response_class="pleased", trust_delta=1)
        for _ in range(3):
            social.observe(**gift, response_class="upset", trust_delta=-1)
        restored = SocialPredictor.from_dict(json.loads(json.dumps(social.to_dict())))
        self.assertEqual(restored.predict(**gift)["expected_class"], "upset")
        self.assertEqual(restored.predict(**gift)["expected_trust_delta"], -0.5)
        for change in (dict(resident="Sol"), dict(mood=0.9), dict(item="bread")):
            self.assertEqual(restored.predict(**(gift | change))["confidence"], 0)

    def test_curiosity_and_preferences(self):
        world, social = WorldPredictor(), SocialPredictor()
        curiosity = EpistemicCuriosity()
        known = dict(action="rest", place="home")
        new = dict(resident="Sol", act="ask")
        for _ in range(8):
            world.observe(**known, outcome="refreshed", body_delta=1)
        goal = curiosity.choose_goal(world, social, [known, new])
        self.assertEqual(goal["resident"], "Sol")
        self.assertFalse(leaks(goal["reason"]))
        self.assertGreater(curiosity.revise_preferences(world, social, {"rest": 1})["rest"], 1)
        self.assertIsNone(curiosity.choose_goal(world, social, []))

    def test_unscripted_eval(self):
        result = unscripted_eval(42)
        self.assertEqual(result, unscripted_eval(42))
        self.assertLess(result["world_error_late"], result["world_error_early"])
        for key in ("error_reduced", "unseen_social_adapted", "delayed_apology_handled",
                    "ambiguous_handled", "curiosity_chose_novel"):
            self.assertTrue(result[key], key)
        self.assertEqual(result["leak_hits"], 0)

    def test_no_numpy_imports(self):
        for node in ast.walk(ast.parse(inspect.getsource(cognition))):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotEqual(alias.name.split(".")[0], "numpy")
            elif isinstance(node, ast.ImportFrom):
                self.assertNotEqual((node.module or "").split(".")[0], "numpy")
