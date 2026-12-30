"""Offline caregiver I/O tests. All tool discovery and playback are simulated."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src.alice.voice import (
    VoiceIO, append_transcript, detect_voice_tools, format_transcript, load_transcript,
)


class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.which = {"say": "/local/say", "rec": "/local/rec"}.get
        self.runner = Mock(return_value=subprocess.CompletedProcess([], 0))

    def test_detection_priority_and_alternatives(self):
        tts = ["say", "espeak-ng", "espeak", "spd-say"]
        stt = ["whisper-cli", "vosk-transcriber", "rec", "arecord"]
        for index in range(4):
            paths = {name: "/bin/" + name for name in tts[index:] + stt[index:]}
            with self.subTest(index=index), patch("src.alice.voice.shutil.which", paths.get):
                self.assertEqual(detect_voice_tools(), dict(
                    tts=paths[tts[index]], stt=paths[stt[index]],
                    tts_available=True, stt_available=True,
                ))

    def test_disabled_and_dry_run(self):
        voice = VoiceIO(which_fn=self.which, runner=self.runner)
        self.assertEqual(voice.status(), dict(
            enabled=False, tts="/local/say", stt="/local/rec",
            tts_available=True, stt_available=True,
        ))
        self.assertTrue(voice.speak("hello")["fallback"])
        voice.enabled = True
        self.assertTrue(voice.speak("hello", dry_run=True)["fallback"])
        self.runner.assert_not_called()

    def test_missing_tools(self):
        voice = VoiceIO(True, {}.get, self.runner)
        self.assertEqual(voice.status(), dict(
            enabled=True, tts=None, stt=None, tts_available=False, stt_available=False,
        ))
        self.assertEqual(voice.speak("hello"), dict(
            text="hello", spoken=False, tool=None, fallback=True,
        ))
        self.runner.assert_not_called()

    def test_safe_argv(self):
        voice = VoiceIO(True, self.which, self.runner, timeout=3)
        text = "Hello 'Viraj'; $(echo test) &\nmore"
        self.assertEqual(voice.speak(text), dict(
            text=text, spoken=True, tool="/local/say", fallback=False,
        ))
        self.runner.assert_called_once_with(
            ["/local/say", text], shell=False, check=False,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3,
        )

    def test_playback_failures(self):
        voice = VoiceIO(True, self.which, self.runner)
        self.runner.return_value = subprocess.CompletedProcess([], 1)
        for error in (None, FileNotFoundError(), subprocess.TimeoutExpired([], 10),
                      RuntimeError("runner failed")):
            with self.subTest(error=error):
                self.runner.side_effect = error
                self.assertEqual(voice.speak("hello"), dict(
                    text="hello", spoken=False, tool="/local/say", fallback=True,
                ))

    def test_listen(self):
        voice = VoiceIO(True, self.which, self.runner)
        reader = Mock(side_effect=["  hello there \n", "", EOFError()])
        self.assertEqual(voice.listen(input_fn=reader), "hello there")
        reader.assert_called_once_with("Viraj> ")
        self.assertEqual(voice.listen("You> ", reader), "")
        reader.assert_called_with("You> ")
        self.assertIsNone(voice.listen(input_fn=reader))
        self.runner.assert_not_called()


class TranscriptTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "nested" / "conversation.jsonl"
        self.entry = dict(hour=0, speaker="Viraj", line="Café?\nTea?", reply="Tea!",
                          mood="happy", stage=2, topic="drinks")

    def test_append_and_load(self):
        self.assertEqual(load_transcript(self.path), [])
        entries = [self.entry, dict(self.entry, hour=1, line="☕")]
        for entry in entries:
            append_transcript(str(self.path), entry)
        lines = self.path.read_text(encoding="utf-8").splitlines()
        self.assertEqual([json.loads(line) for line in lines], entries)
        self.assertEqual(load_transcript(self.path), entries)

    def test_encoding_failure_preserves_previous_entry(self):
        append_transcript(self.path, self.entry)
        with self.assertRaises(TypeError):
            append_transcript(self.path, dict(self.entry, reply=object()))
        self.assertEqual(load_transcript(self.path), [self.entry])

    def test_format(self):
        self.assertEqual(format_transcript([]), "")
        self.assertEqual(format_transcript([self.entry]),
                         "[hour 0 | mood=happy | stage=2 | topic=drinks]\n"
                         "Viraj> Café?\nTea?\nAlice> Tea!")
