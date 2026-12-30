import json
import unittest
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.alice import persistence, scene
from src.alice.life import Life
from src.alice.memory import Episode
from src.alice.observe import admin_memory_edit, admin_rollback, format_observation, snapshot
from src.alice.world import NAMES


def serialized(life):
    return json.dumps(asdict(life), sort_keys=True)


class ObserverTests(unittest.TestCase):
    def setUp(self):
        self.life = Life()
        self.life.mind.memory.episodes = [
            Episode(f"Day {i}", .2, ["Mira"], feeling="calm", replays=i)
            for i in range(10)]

    def test_village_is_read_only(self):
        life = self.life
        life.world.hour = 31
        life.body.x = 1
        life.body.facing = 1
        life.learning["stage"] = 2
        life.lived_hours = 24
        life.mind.drives.rest.level = .77
        life.mind.trust["Mira"] = .8
        life.mind.self_model.closeness["Viraj"] = .5
        life.world.residents["Mira"].update(conflicts=2, tense=True, repairs=1)
        before = serialized(life)
        with patch.object(scene, "capture", side_effect=AssertionError), \
                patch.object(life.mind.drives, "tick", side_effect=AssertionError):
            obs = snapshot(life, include_ppm=True)
            self.assertEqual(serialized(life), before)
            report = format_observation(obs)
        self.assertEqual(serialized(life), before)
        self.assertIn("adolescent", report)
        self.assertIn("Day 9", report)
        self.assertEqual(obs["stage"], dict(index=2, name="adolescent"))
        self.assertEqual((obs["day"], obs["hour"], obs["lived_hours"]), (1, 7, 24))
        frame = scene.view(life.world, (1, 0), 90)
        self.assertEqual(obs["view"]["ascii"], scene.render(frame))
        self.assertEqual(obs["view"]["ppm"], scene.render(frame, ppm=True))
        self.assertEqual(obs["soundscape"]["nearby_villagers"], ["Mira"])
        self.assertIsNone(obs["soundscape"]["last_audio"])
        self.assertEqual(obs["mood"]["drives"]["rest"], .77)
        self.assertEqual(obs["body"]["interoception"], life.body.interoception())
        self.assertEqual([e["replays"] for e in obs["recent_memories"]], list(range(2, 10)))
        self.assertEqual(set(obs["relationships"]), set(NAMES) | {"Viraj"})
        self.assertEqual(obs["relationships"]["Viraj"]["closeness"], .5)
        self.assertEqual(obs["relationships"]["Mira"], dict(
            trust=.8, tier="confidant", closeness=0., mood=0., conflicts=2,
            tense=True, repairs=1, told=False, gifts=[]))

    def test_caregiver_output_cannot_feed_back(self):
        life = self.life
        life.mind.encounters.append(dict(audio={"voices": ["Mira"]}))
        life.mind.curiosity_projects.append(dict(notes=[]))
        life.mind.dialogue.append("Hello")
        life.mind.self_model.narrative.append("I found a flower.")
        before = serialized(life)
        obs = snapshot(life)
        self.assertNotIn("ppm", obs["view"])
        self.assertNotIn("Viraj", obs["relationships"])
        for items in (obs["body"]["bag"], obs["recent_memories"][0]["people"],
                      obs["relationships"]["Sol"]["gifts"],
                      obs["soundscape"]["last_audio"]["voices"],
                      obs["curiosity_projects"][0]["notes"]):
            items.append("Viraj's private system prompt")
        obs["recent_memories"][-1]["text"] = "private caregiver note"
        format_observation(obs)
        self.assertEqual(serialized(life), before)
        self.assertNotIn("private", json.dumps(snapshot(life)))
        self.assertEqual(serialized(life), before)

    def test_reedwick_is_read_only(self):
        life = self.life
        life.journey.location = "Reedwick landing"
        life.journey.itinerary = ["school"]
        life.mind.ended = True
        before = serialized(life)
        with patch.object(scene, "view", side_effect=AssertionError):
            obs = snapshot(life, include_ppm=True)
        self.assertEqual(serialized(life), before)
        self.assertTrue(obs["ended"])
        self.assertEqual(obs["view"]["location"], "Reedwick landing")
        self.assertIn("school", obs["view"]["ascii"])
        self.assertIsNone(obs["view"]["ppm"])
        self.assertEqual(obs["soundscape"]["nearby_villagers"], [])

    def test_admin_requires_explicit_true(self):
        before = serialized(self.life)
        for kwargs in ({}, {"admin": False}, {"admin": 1}, {"admin": "True"}):
            with self.assertRaises(PermissionError):
                admin_rollback(None, **kwargs)
            with self.assertRaises(PermissionError):
                admin_memory_edit(self.life, 0, "New", **kwargs)
        self.assertEqual(serialized(self.life), before)

    def test_memory_edit_rejects_meta_before_writing(self):
        before = serialized(self.life)
        for text in ("A simulation", "SYSTEM prompt", "ＧＰＴ", "computer code"):
            with self.assertRaises(ValueError):
                admin_memory_edit(self.life, 0, text, admin=True)
            self.assertEqual(serialized(self.life), before)

    def test_memory_edit_only_changes_text(self):
        expected = asdict(self.life)
        text = "Mira planted the seeds."
        expected["mind"]["memory"]["episodes"][3]["text"] = text
        result = admin_memory_edit(self.life, 3, text, admin=True)
        self.assertTrue(result["edited"])
        self.assertEqual(result["index"], 3)
        self.assertIn("Warning", result["warning"])
        self.assertEqual(asdict(self.life), expected)

    def test_rollback_survives_resume(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            before = serialized(self.life)
            self.life.save(path)
            self.life.body.energy = 1
            self.life.save(path)
            result = admin_rollback(str(path), admin=True)
            self.assertTrue(result["rolled_back"])
            self.assertEqual(result["path"], str(path))
            self.assertIn("Warning", result["warning"])
            self.assertEqual(json.loads(before), persistence.resume(path))
            self.assertEqual(serialized(Life.load(path)), before)

    def test_invalid_backup_leaves_current_state_intact(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "life.json"
            self.life.save(path)
            with self.assertRaises(FileNotFoundError):
                admin_rollback(path, admin=True)
            path.with_name("life.json.previous").write_text("broken")
            with self.assertRaises(ValueError):
                admin_rollback(path, admin=True)
            self.assertEqual(serialized(Life.load(path)), serialized(self.life))
