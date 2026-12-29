"""Tests for Phase E: Caregiver conversation polish, transcripts, voice, observer, demo, and admin guards."""
import io
import json
import unittest
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.alice import cli
from src.alice.demo import run_demo
from src.alice.life import Life
from src.alice.talk import Channel
from src.alice.voice import VoiceIO, load_transcript, format_transcript
from src.alice.village import leaks


class PhaseECaregiverTests(unittest.TestCase):
    def test_channel_transcript_voice_and_readonly_observe(self):
        with TemporaryDirectory() as tmp:
            tpath = Path(tmp) / "transcript.jsonl"
            spoken = []
            voice = VoiceIO(
                enabled=True,
                which_fn=lambda name: "/usr/bin/say" if name == "say" else None,
                runner=lambda argv, **kw: spoken.append((argv, kw)),
            )
            life = Life()
            ch = Channel(life, transcript_path=tpath, voice=voice)
            r1 = ch.turn("Hello Alice, I love you.", "Viraj")
            r2 = ch.turn("I walked near the garden and saw a flower.", "Viraj")
            self.assertGreater(life.mind.trust.get("Viraj", 0.0), 0.0)
            self.assertEqual(len(spoken), 2)
            self.assertFalse(spoken[0][1].get("shell", False))

            entries = load_transcript(tpath)
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[0]["reply"], r1)
            self.assertIn("Viraj", format_transcript(entries))

            # Unprompted question from Alice
            q = ch.ask_unprompted("Viraj")
            self.assertTrue(q.endswith("?"))
            self.assertEqual(leaks(r1 + " " + r2 + " " + q), [])

            # Read-only caregiver observation causes ZERO mutation
            before = json.dumps(asdict(life), sort_keys=True)
            obs = ch.observe()
            after = json.dumps(asdict(life), sort_keys=True)
            self.assertEqual(before, after)
            self.assertIn("view", obs)
            self.assertIn("relationships", obs)
            self.assertIn("Viraj", obs["relationships"])

    def test_cli_observe_and_admin_memory_edit_guard(self):
        with TemporaryDirectory() as tmp:
            state = Path(tmp) / "alice.json"
            life = Life()
            life.mind.experience("I walked along the sunlit lane.", 0.3, [])
            life.save(state)

            out = io.StringIO()
            with patch("sys.argv", ["alice", "--state", str(state), "--admin"]), patch(
                "builtins.input",
                side_effect=[
                    "/observe",
                    "/edit-memory 0 I saw a robot.",  # must be rejected as meta leak
                    "/edit-memory 0 I walked along the quiet bridge.",
                    "/quit",
                ],
            ), patch("sys.stdout", out):
                cli.main()
            text = out.getvalue()
            self.assertIn("Warning:", text)
            self.assertIn("Memory edit rejected", text)
            reloaded = Life.load(state)
            self.assertEqual(reloaded.mind.memory.episodes[0].text, "I walked along the quiet bridge.")
            self.assertEqual(leaks(reloaded.mind.memory.episodes[0].text), [])

    def test_first_conversation_demo(self):
        res = run_demo(hours=4)
        self.assertEqual(len(res["transcript"]), 5)
        self.assertGreater(res["trust_viraj"], 0.0)
        self.assertTrue(res["unprompted"].endswith("?"))
        all_lines = " ".join(r for _, r in res["transcript"]) + " " + res["unprompted"] + " " + res["dream"]
        self.assertEqual(leaks(all_lines), [])


if __name__ == "__main__":
    unittest.main()
