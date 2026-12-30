"""Exercise private deliberation and memory-only imagery against Alice's real state."""

from copy import deepcopy
import unittest
from xml.etree import ElementTree as ET

from src.alice.body import Body
from src.alice.memory import Episode
from src.alice.mind import Mind
from src.alice.thinking import (TextThinker, ThinkingEngine, VisualThinker,
                                compare_visual_expectation, thinking_eval)
from src.alice.village import leaks


def tile(place, person=None, *items):
    return dict(place=place, person=person, items=list(items))


class ThinkingTests(unittest.TestCase):
    def setUp(self):
        self.mind = Mind(clock=42, route=["0,0"], landmarks={
            "0,0": tile("room"), "1,0": tile("garden", "Mira", "rose"),
            "2,0": tile("library"), "0,1": tile("lane"), "1,1": tile("bridge"),
            "2,1": tile("path")})
        self.text = TextThinker()
        self.eye = VisualThinker()
        self.engine = ThinkingEngine()

    def clean(self, value):
        if isinstance(value, str):
            self.assertEqual(leaks(value), [], value)
        elif isinstance(value, dict):
            for child in value.values():
                self.clean(child)
        elif isinstance(value, list):
            for child in value:
                self.clean(child)

    def sketch(self, result):
        self.clean(result)
        self.assertTrue(result["ascii"].strip())
        self.assertTrue(result["caption"])
        root = ET.fromstring(result["svg"])
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertTrue(root.findtext("{*}title"))
        for node in root.iter():
            self.clean(node.text)

    def test_stages(self):
        self.mind.memory.episodes.append(Episode("rose petals", .3, [], time=10))
        thoughts = []
        for stage in range(4):
            self.mind.stage = stage
            row = self.text.think_text(self.mind, "rose")
            self.assertEqual(row["kind"], "text")
            self.assertEqual(row["stage"], stage)
            self.assertFalse(row["bypassed"])
            self.assertEqual(len(row["options"]), 2 if stage >= 2 else 0)
            self.assertEqual(bool(row["weighing"]), stage > 0)
            if stage:
                self.assertIn("Because", row["weighing"])
                self.assertIn("rose petals", row["recall"])
            thoughts.append(row["monologue"])
        self.assertEqual(len(set(thoughts)), 4)
        self.assertEqual(list(map(len, thoughts)), sorted(map(len, thoughts)))

    def test_goals_affect_topics_and_perspective(self):
        m = self.mind
        m.stage = 3
        m.drives.rest.level = 1
        m.affect.valence = -.5
        m.goals.append(dict(action="visit", status="pursued"))
        m.topics["Mira"] = {"last": "seeds"}
        m.models["Mira"] = {"mood": "upset"}
        row = self.text.think_text(m, speaker="Mira")
        for word in ("sad", "rest", "visit", "seeds", "Mira"):
            self.assertIn(word, row["monologue"])
        self.assertIn("space", row["conclusion"])

    def test_boredom_step_and_reflection(self):
        m = self.mind
        m.stage = 2
        m.boredom = .9
        m.memory.episodes.append(Episode("rain", .1, []))
        before = deepcopy(m)
        step = self.text.think_step(m, dict(body=Body().sense(), seen=m.landmarks),
                                    {"action": "explore"}, "walk")
        for word in ("room", "walk", "explore", "new"):
            self.assertIn(word, step["monologue"])
        self.assertIn("rain", self.text.reflect_text(m)["monologue"])
        self.assertIn("snow", self.text.reflect_text(m, "snow")["monologue"])
        self.assertEqual(m, before)

    def test_explicit_recall_overrides_recent(self):
        self.mind.stage = 1
        self.mind.memory.episodes.append(Episode("rain", .9, []))
        for event in ("wind", {"text": "wind"}, Episode("wind", .1, [])):
            self.assertIn("wind", self.text.think_text(self.mind, recalled=[event])["recall"])
        self.assertFalse(self.text.think_text(self.mind, recalled=[])["recall"])

    def test_ended(self):
        m = self.mind
        m.ended = True
        m.thoughts = [{"old": True}]
        before = deepcopy(vars(m))
        row = self.engine.think(m, "hello", target_place="garden")
        self.assertIsNone(row["visual"])
        for text in (row["text"], self.text.reflect_text(m), self.text.think_step(m, {}, "", "")):
            self.assertTrue(text["bypassed"])
            self.assertEqual(text["monologue"], "")
        self.assertEqual(vars(m), before)

    def test_place_and_gallery(self):
        m = self.mind
        m.gallery["shape"] = "fern"
        m.gallery["unrelated"] = "boat"
        m.encounters.append(dict(place="garden", sight=["shape"], light="dusk"))
        m.bindings.append(dict(place="garden", sight=["rose", "bee"]))
        before = deepcopy(m)
        scene = self.eye.imagine_place(m, "garden")
        self.sketch(scene)
        self.assertEqual(scene["people"], ["Mira"])
        self.assertEqual(scene["items"], ["rose"])
        self.assertEqual(scene["elements"], ["Mira", "rose", "fern", "bee"])
        self.assertEqual(scene["lighting"], "dusk")
        self.assertTrue(0 < scene["clarity"] <= 1)
        self.assertEqual(self.eye.imagine_place(m)["place"], "room")
        self.assertEqual(m, before)

    def test_unknown(self):
        m = Mind()
        for result in (self.eye.imagine_place(m), self.eye.imagine_from_cue(m, "rain")):
            self.sketch(result)
            self.assertFalse(result["grounded"])
            self.assertEqual(result["clarity"], 0)
        self.assertFalse(self.eye.imagine_next_view(m)["known"])
        self.assertFalse(self.eye.visualize_route(m, "room")["reachable"])

    def test_shortest_and_zero_length(self):
        route = self.eye.visualize_route(self.mind, "library")
        self.sketch(route)
        self.assertEqual(route["path"], ["0,0", "1,0", "2,0"])
        self.assertEqual(route["landmarks_along_way"], ["room", "garden", "library"])
        self.assertEqual(route["steps"], 2)
        here = self.eye.visualize_route(self.mind, "library", "2,0")
        self.assertTrue(here["reachable"])
        self.assertEqual(here["steps"], 0)

    def test_detours_and_disconnected(self):
        for block in ("gate", "wall", "river", "door"):
            self.mind.landmarks["1,0"] = tile(block)
            route = self.eye.visualize_route(self.mind, "library")
            self.assertEqual(route["steps"], 4)
            self.assertIn("1,0", route["blocked_detours"])
            self.assertNotIn("1,0", route["path"])
            self.assertFalse(self.eye.visualize_route(self.mind, block)["reachable"])
        del self.mind.landmarks["1,1"]
        self.assertFalse(self.eye.visualize_route(self.mind, "library")["reachable"])

    def test_cues(self):
        m = self.mind
        m.bindings.append(dict(place="hill", sound={"heard": ["bell"]},
                               touch={"texture": "rough"}, words="a red kite", sight=["kite"]))
        m.encounters.append(dict(place="lane", audio={"voice": "Jun"}, sight=["cart"]))
        for cue, source, element in (("BELL", "bindings", "kite"), ("rough", "bindings", "kite"),
                                     ("red", "bindings", "kite"), ("Jun", "encounters", "cart"),
                                     ("Mira", "landmarks", "rose")):
            row = self.eye.imagine_from_cue(m, cue)
            self.sketch(row)
            self.assertEqual(row["grounding_source"], source)
            self.assertIn(element, row["elements"])
        self.assertEqual(self.eye.imagine_from_cue(m, "ell")["grounding_source"], "none")

    def test_preview_turn_walk_and_bump(self):
        b = Body()
        turn = self.eye.imagine_next_view(self.mind, b, "turn")
        self.assertEqual(turn["expected_place"], "lane")
        self.assertTrue(compare_visual_expectation(turn, dict(body=b.sense(), seen=self.mind.landmarks))["matched"])
        walk = self.eye.imagine_next_view(self.mind, b)
        self.sketch(walk)
        self.assertEqual(walk["expected_entities"], ["Mira", "rose"])
        self.assertEqual(b, Body())
        self.mind.landmarks["1,0"] = tile("wall")
        self.assertEqual(self.eye.imagine_next_view(self.mind, b)["expected_place"], "room")
        self.assertFalse(self.eye.imagine_next_view(self.mind, Body(facing=3))["known"])

    def test_observed_village_step(self):
        from src.alice.senses import observe
        from src.alice.world import World

        m, body, world = Mind(clock=10), Body(), World()
        m.perceive(observe(body, world))
        room = self.eye.imagine_place(m)
        self.assertEqual(room["lighting"], world.conditions[0])
        self.assertIn("cup", room["items"])
        prediction = self.eye.imagine_next_view(m, body)
        self.assertTrue(body.act("walk", world))
        comparison = compare_visual_expectation(prediction, observe(body, world))
        self.assertTrue(comparison["matched"], comparison)

    def test_surprises(self):
        pred = self.eye.imagine_next_view(self.mind, Body())
        actual = dict(body=Body(x=1).sense(), seen=self.mind.landmarks)
        self.assertTrue(self.eye.compare_visual_expectation(pred, actual)["matched"])
        actual["seen"]["1,0"] = tile("pond", "Jun", "shell")
        diff = compare_visual_expectation(pred, actual)
        self.assertFalse(diff["matched"])
        for word in ("pond", "Mira", "rose", "Jun", "shell"):
            self.assertIn(word, diff["summary"])

    def test_dispatch_and_history(self):
        m = self.mind
        for args, mode in (({}, "place"), ({"cue": "rose"}, "cue"),
                           ({"body": Body()}, "preview"), ({"target_place": "garden"}, "route")):
            self.assertEqual(self.engine.think(m, **args)["visual"]["mode"], mode)
        self.assertEqual(len(m.thoughts), 4)
        m.thoughts.clear()
        for i in range(70):
            m.clock = i
            result = self.engine.think(m, str(i))
        self.assertEqual([r["time"] for r in m.thoughts], list(range(6, 70)))
        result["text"]["options"].append("changed")
        self.assertEqual(m.thoughts[-1]["text"]["options"], [])

    def test_vocabulary_and_xml(self):
        m = self.mind
        m.stage = 3
        m.landmarks["1,0"] = tile("A & <B>\x00", "ＡＩ", "tokens", "x < y")
        m.goals.append(dict(action="coding", status="pursued"))
        self.clean(self.engine.think(m, "GPT", "robot", ["software"], cue="computer"))
        self.clean(self.text.think_step(m, {}, "model", "training"))
        self.sketch(self.eye.imagine_place(m, "A & <B>\x00"))
        self.sketch(self.eye.imagine_next_view(m, Body()))
        self.sketch(self.eye.visualize_route(m, "system"))
        self.clean(compare_visual_expectation(self.eye.imagine_next_view(m, Body()), tile("AI", "LLM")))

    def test_evaluation(self):
        report = thinking_eval(7)
        self.assertEqual(report, self.engine.thinking_eval(7))
        self.assertEqual(report["leak_hits"], 0)
        self.assertEqual([s["stage"] for s in report["stages"]], list(range(4)))
        self.assertTrue(report["bypassed"] and report["svg_valid"])
        self.assertTrue(report["comparison"]["matched"])
        self.assertTrue(report["route"]["reachable"])
        self.assertTrue(report["cue"]["grounded"] and report["place"]["grounded"])
