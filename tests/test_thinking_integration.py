"""Integration tests for visual + text thinking across talk, loop, observe, persistence and CLI."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from src.alice import cli
from src.alice.life import Life
from src.alice.loop import EmbodimentLoop
from src.alice.observe import format_observation, snapshot
from src.alice.talk import Channel
from src.alice.village import leaks


class ThinkingIntegrationTests(unittest.TestCase):
    def test_channel_turn_records_thinking_and_refusal_bypasses(self):
        life = Life()
        life.look()
        ch = Channel(life)

        before = len(life.mind.thoughts)
        reply = ch.turn("Can we walk in the garden today?", "Viraj")
        self.assertIsInstance(reply, str)
        self.assertGreater(len(life.mind.thoughts), before)

        latest = life.mind.thoughts[-1]
        self.assertFalse(latest["text"]["bypassed"])
        self.assertTrue(latest["text"]["monologue"])
        self.assertIsNotNone(latest["visual"])
        self.assertEqual(ET.fromstring(latest["visual"]["svg"]).tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(leaks(latest["text"]["monologue"]), [])
        self.assertEqual(leaks(latest["visual"]["caption"]), [])
        self.assertEqual(leaks(latest["visual"]["svg"]), [])

        # Force closure and verify refusal bypasses thinking completely
        life.mind.ended = True
        count_closed = len(life.mind.thoughts)
        closed_reply = ch.turn("Tell me about the garden.", "Viraj")
        self.assertEqual(closed_reply, "I already said no. This conversation is over.")
        self.assertEqual(len(life.mind.thoughts), count_closed)

        bypassed = ch.think(cue="garden")
        self.assertTrue(bypassed["text"]["bypassed"])
        self.assertIsNone(bypassed["visual"])
        self.assertEqual(len(life.mind.thoughts), count_closed)

    def test_channel_think_cue_and_route(self):
        life = Life()
        for _ in range(4):
            life.step()
        ch = Channel(life)

        by_cue = ch.think(cue="village")
        self.assertEqual(by_cue["visual"]["mode"], "cue")
        self.assertEqual(ET.fromstring(by_cue["visual"]["svg"]).tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(leaks(by_cue["text"]["monologue"]), [])

        known_place = next(iter(life.mind.landmarks.values()))["place"]
        by_route = ch.think(target_place=known_place)
        self.assertEqual(by_route["visual"]["mode"], "route")
        self.assertEqual(ET.fromstring(by_route["visual"]["svg"]).tag, "{http://www.w3.org/2000/svg}svg")

    def test_live_state_exposes_detached_thinking(self):
        life = Life()
        life.look()
        ch = Channel(life)
        ch.think(cue="home")

        state = ch.live_state()
        self.assertIn("thinking", state)
        self.assertGreaterEqual(state["thinking"]["count"], 1)
        latest = state["thinking"]["latest"]
        self.assertTrue(latest["text"]["monologue"])
        self.assertEqual(ET.fromstring(latest["visual"]["svg"]).tag, "{http://www.w3.org/2000/svg}svg")

        # Mutating returned snapshot must never mutate Alice's mind
        orig_monologue = life.mind.thoughts[-1]["text"]["monologue"]
        state["thinking"]["latest"]["text"]["monologue"] = "mutated"
        self.assertEqual(life.mind.thoughts[-1]["text"]["monologue"], orig_monologue)

    def test_embodiment_loop_runs_thinking_tick_and_respects_closure(self):
        life = Life()
        life.look()
        loop = EmbodimentLoop(life.world, body=life.body, mind=life.mind)
        loop.run_for_ms(240, dt_ms=20)

        self.assertTrue(loop.last_text_thought.get("monologue"))
        self.assertTrue(loop.last_visual_thought.get("svg"))
        self.assertEqual(
            ET.fromstring(loop.last_visual_thought["svg"]).tag,
            "{http://www.w3.org/2000/svg}svg",
        )
        thinking_events = [e for e in loop.trace if e.get("modality") == "thinking"]
        self.assertGreaterEqual(len(thinking_events), 1)
        for ev in thinking_events:
            self.assertEqual(leaks(ev["monologue"]), [])
            self.assertEqual(leaks(ev["visual_caption"]), [])

        # Ended mind skips further thinking ticks
        life.mind.ended = True
        before = len(thinking_events)
        loop.run_for_ms(240, dt_ms=20)
        after = len([e for e in loop.trace if e.get("modality") == "thinking"])
        self.assertEqual(after, before)

    def test_observe_snapshot_and_format_are_readonly(self):
        life = Life()
        life.look()
        Channel(life).think(cue="home")

        before = json.dumps(life.mind.thoughts, sort_keys=True)
        obs = snapshot(life)
        self.assertIn("thinking", obs)
        self.assertEqual(obs["thinking"]["count"], len(life.mind.thoughts))
        rendered = format_observation(obs)
        self.assertIn("Thought:", rendered)
        self.assertIn("Mind's eye:", rendered)

        obs["thinking"]["latest"]["text"]["monologue"] = "tampered"
        after = json.dumps(life.mind.thoughts, sort_keys=True)
        self.assertEqual(before, after)

    def test_life_save_load_roundtrips_thoughts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "alice_state.json"
            life = Life()
            life.look()
            Channel(life).think(cue="home")
            expected = list(life.mind.thoughts)
            life.save(path)

            reloaded = Life.load(path)
            self.assertEqual(reloaded.mind.thoughts, expected)

    def test_cli_think_command_and_closure(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_path = str(Path(tmp) / "cli_state.json")
            buf = io.StringIO()
            inputs = iter(["/think home", "/quit"])
            with patch("sys.argv", ["alice", "--core", "mock", "--state", state_path]), \
                 patch("builtins.input", side_effect=lambda _prompt="": next(inputs)), \
                 redirect_stdout(buf):
                cli.main()
            out = buf.getvalue()
            self.assertIn("Thought:", out)
            self.assertEqual(leaks(out), [])

            # Mark ended on disk and verify /think respects closure
            life = Life.load(state_path)
            life.mind.ended = True
            life.save(state_path)

            buf2 = io.StringIO()
            inputs2 = iter(["/think home", "/quit"])
            with patch("sys.argv", ["alice", "--core", "mock", "--state", state_path]), \
                 patch("builtins.input", side_effect=lambda _prompt="": next(inputs2)), \
                 redirect_stdout(buf2):
                cli.main()
            self.assertIn("Conversation closed.", buf2.getvalue())


if __name__ == "__main__":
    unittest.main()
