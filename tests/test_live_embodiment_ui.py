import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
from xml.etree import ElementTree

from src.alice import render25d, voice
from src.alice.village import leaks


class VillageView(unittest.TestCase):
    def setUp(self):
        self.world = SimpleNamespace(
            hour=12, weather="clear", season="spring",
            place=lambda p: "river" if p[0] == 4 else "lane",
            residents={"Mira": (2, 0), "Ben": (-2, 0)},
            landmarks={(3, -2): "library", (3, 2): "tree"}, items={"cup": (3, 1)},
        )

    def test_frame(self):
        for hour, light, weather, mark in [
            (12, "day", "clear", "(O)"), (18, "dusk", "rain", "/"),
            (23, "night", "snow", "*"),
        ]:
            with self.subTest(hour=hour):
                self.world.hour, self.world.weather = hour, weather
                frame = render25d.render_25d_frame(self.world, holding="apple")
                self.assertEqual((frame["lighting"], frame["weather"]), (light, weather))
                self.assertEqual(frame["holding"], "apple")
                self.assertIn(mark, frame["ascii"].splitlines()[0] if hour != 12 else frame["ascii"])
                for token in ("Mira", "standing", "<apple>", "~", frame["caption"]):
                    self.assertIn(token, frame["ascii"])
                self.assertFalse(leaks(frame["ascii"]))
                self.assertEqual([p["name"] for p in frame["visible_residents"]], ["Mira"])
        reverse = render25d.render_25d_frame(self.world, facing=180)
        self.assertEqual(reverse["visible_residents"][0]["name"], "Ben")

    def test_svg(self):
        def draw():
            return render25d.render_25d_svg(self.world, holding="cup & <tea>")
        day = draw()
        self.assertEqual(day, draw())
        self.assertTrue(day.startswith("<svg") and day.endswith("</svg>"))
        self.assertIn("cup & <tea>", "".join(ElementTree.fromstring(day).itertext()))
        self.world.hour = 23
        night = draw()
        self.assertNotEqual(day, night)
        self.world.weather = "rain"
        rain = draw()
        self.assertNotEqual(night, rain)
        self.world.weather = "snow"
        self.assertNotEqual(rain, draw())
        ElementTree.fromstring(draw())

    def test_no_numpy(self):
        for module in (render25d, voice):
            tree = ast.parse(Path(module.__file__).read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertNotEqual((node.module or "").split(".")[0], "numpy")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotEqual(alias.name.split(".")[0], "numpy")


class AudioInput(unittest.TestCase):
    def setUp(self):
        self.runner = Mock(return_value=SimpleNamespace(returncode=0, stdout=" Hello!\n"))
        self.io = voice.VoiceIO(True, lambda name: name, self.runner, timeout=5)

    def test_transcription(self):
        self.assertEqual(self.io.status()["tts"], "piper")
        result = self.io.listen_audio("one two.wav")
        self.assertEqual(result, dict(text="Hello!", source="stt", tool="whisper-cli", fallback=False))
        args, options = self.runner.call_args
        self.assertEqual(args[0], ["whisper-cli", "-f", "one two.wav"])
        self.assertIs(options["shell"], False)
        self.assertEqual(options["timeout"], 5)

    def test_failure(self):
        self.runner.side_effect = OSError()
        result = self.io.listen_audio("a.wav", input_fn=lambda prompt: " hello ")
        self.assertEqual(result, dict(text="hello", source="text", tool="whisper-cli", fallback=True))

    def test_disabled_and_dry_run(self):
        for enabled in (False, True):
            self.io.enabled = enabled
            result = self.io.listen_audio("a.wav", input_fn=lambda p: "hi", dry_run=enabled)
            self.assertEqual(result["source"], "text")
            self.assertTrue(result["fallback"])
        self.runner.assert_not_called()
