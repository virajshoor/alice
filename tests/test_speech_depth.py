import unittest
from unittest.mock import patch

import numpy as np

from src.alice.life import Life
from src.alice.memory import Episode, words
from src.alice.mind import Mind
from src.alice.slm import dialogue
from src.alice.slm.dialogue import Speech, evaluate_qa, stage_samples
from src.alice.talk import Channel
from src.alice.village import ORIGIN, leaks


class SpeechDepth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mind = Mind()
        cls.mind.experience("I found a flower.", 0, ["Viraj"])
        cls.core = Speech(cls.mind)

    def test_training(self):
        c = self.core.model.config
        self.assertEqual((c.width, c.hidden, c.depth, c.heads, c.context), (64, 128, 3, 4, 36))
        metrics = self.core.metrics
        self.assertEqual(metrics["params"], sum(w.size for w in self.core.model.w.values()))
        self.assertEqual(metrics["vocab_size"], len(self.core.lex))
        self.assertEqual(metrics["probe_loss"], metrics["best_probe_loss"])
        self.assertLess(metrics["probe_loss"], np.log(c.vocab))

    def test_rollback_restores_weights(self):
        def damage(model, rows, steps, lr):
            model.w["out"].fill(0)

        def loss(model, probe):
            return 1. if model.w["out"].any() else 2.

        with patch.object(dialogue, "train", damage), patch.object(dialogue, "_probe_loss", loss):
            core = Speech(Mind())
        self.assertEqual(core.metrics["rollbacks"], core.metrics["epochs"])
        self.assertTrue(core.model.w["out"].any())
        self.assertEqual(core.metrics["probe_loss"], 1.)

    def test_ablations(self):
        core = self.core
        with patch.object(core.model, "forward", wraps=core.model.forward) as forward:
            for options in (dict(blind=True), dict(retrieval=False), {}):
                forward.reset_mock()
                core.decode("remember", "flower", 0, raw=True, **options)
                prefix = [core.lex[i] for i in forward.call_args_list[0].args[0]]
                if "blind" in options:
                    self.assertEqual(prefix, ["remember", ":"])
                elif options:
                    self.assertNotIn("flower", prefix)
                    self.assertGreater(len(prefix), 2)
                else:
                    self.assertEqual(prefix, ["remember", "flower", ":"])
        with patch.object(dialogue, "Speech", return_value=core):
            scores = evaluate_qa(self.mind)
        self.assertEqual(set(scores), {"with_retrieval", "without_retrieval", "intent_only", "final"})
        self.assertEqual(scores["final"], 1.)
        for baseline in ("without_retrieval", "intent_only"):
            self.assertGreater(scores["with_retrieval"], scores[baseline])

    def test_stages(self):
        with patch.object(dialogue, "Speech", return_value=self.core):
            samples = stage_samples(self.mind)
        self.assertEqual(set(samples), set(range(4)))
        self.assertEqual(len({row["remember"] for row in samples.values()}), 4)
        for stage, row in samples.items():
            self.assertFalse(leaks(str(row)))
            for key, value in dict(name="Alice", where="village", feel="calm",
                                   need="curiosity", remember="flower").items():
                self.assertIn(value.lower(), words(row[key]))
                if stage == 0:
                    self.assertTrue(2 <= len(row[key].split()) <= 5)
            if stage >= 2:
                self.assertTrue(row["remember"].endswith("?"))

    def test_turns(self):
        channel = Channel(Life())
        channel.core = self.core
        channel.life.mind.stage = 3
        self.assertIn("?", channel.turn("I found a book."))
        channel.life.world.hour += 24
        self.assertIn("book", channel.turn("Hello."))
        channel.turn("How are you feeling?")
        reply = channel.turn("Do you remember it?")
        self.assertIn("book", reply)
        self.assertIn("?", reply)
        self.assertEqual(channel.turn("Where were you born?"), ORIGIN)
        for line in ("No.", "I disagree.", "Wrong."):
            self.assertIn("wrong", channel.turn(line))
        for line in ("Sorry.", "Forgive me.", "I apologise."):
            self.assertIn("sorry", channel.turn(line))
        self.assertIn("Viraj", channel.turn("Goodnight."))
        channel.turn("You are a machine.")
        self.assertFalse(leaks(str(channel.life.mind.dialogue)))

    def test_sources(self):
        m = Mind(stage=3)
        cue = Episode("A robot found a shell.", 0, [])
        line = self.core.respond(m, "Remember?", [cue])
        self.assertIn("shell", line)
        self.assertFalse(leaks(line))
        m.encounters.append(dict(sight=["flower"], words=""))
        self.assertIn("flower", self.core.respond(m, "Remember?", []))
        m.drives.curiosity.level = .9
        line = self.core.respond(m, "Hello.", [])
        self.assertIn("flower", line)
        self.assertTrue(line.endswith("?"))
