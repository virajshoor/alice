import json
import math
import unittest

import numpy as np

from src.alice.hearing import HearingStream
from src.alice.slm.acoustic import (
    PITCH, VoiceLearner, classify_signal, hearing_eval, localize,
    mix_environment, sound, voice_features,
)
from src.alice.world import World


class Hearing(unittest.TestCase):
    def test_encounters(self):
        learner = VoiceLearner()
        learner.enroll("Mira", sound("river", 0, 0))
        self.assertEqual(learner.to_dict(), {})
        learner.enroll("friend", sound("Sol", 1, 2))
        self.assertEqual(learner.identify(sound("Mira", 0, 1))[0], "unknown")
        learner.enroll("friend", sound("Sol", -2, 1))
        restored = VoiceLearner.from_dict(json.loads(json.dumps(learner.to_dict())))
        sample = sound("Sol", -3, 4) + .1*sound("river", 1, 2)
        self.assertEqual(restored.identify(sample), learner.identify(sample))
        self.assertEqual(restored.identify(sample)[0], "friend")
        self.assertEqual(restored.identify(sample, 1.)[0], "unknown")
        self.assertEqual(restored.identify(sound("market", 0, 1))[0], "unknown")

    def test_signals(self):
        quiet = np.zeros((2000, 2))
        self.assertEqual(classify_signal(quiet)["kind"], "silence")
        self.assertEqual(localize(quiet)["side"], "center")
        for name in (*PITCH, "birds", "market", "river", "footsteps"):
            sample = sound(name, -1, 3)
            self.assertEqual(classify_signal(sample)["kind"],
                             "speech" if name in PITCH else "noise", name)
            self.assertEqual(voice_features(sample).shape, voice_features(quiet).shape)
            self.assertTrue(np.isfinite(voice_features(sample)).all())

    def test_turning(self):
        world = World()
        pos = next(p for p, name in world.villagers.items() if name == "Mira")
        origin = pos[0]-4, pos[1]-3
        for direction, sign in [((1, 0), 1), ((-1, 0), -1)]:
            sample = mix_environment(world, origin, direction, "Mira", noise_scale=0)
            result = localize(sample)
            self.assertAlmostEqual(result["distance"], 5)
            self.assertAlmostEqual(result["lateral"], sign*.6)
            self.assertAlmostEqual(result["bearing_deg"], sign*math.degrees(math.asin(.6)))
            self.assertEqual(result["side"], "right" if sign > 0 else "left")
        np.testing.assert_array_equal(mix_environment(world, origin, (1, 0)),
                                      mix_environment(world, origin, (1, 0)))

    def test_habituation(self):
        stream = HearingStream()
        loud = sound("river", -.5, 0)
        self.assertFalse(stream.can_interrupt(True, .2))
        self.assertTrue(stream.can_interrupt(True, .9))
        self.assertTrue(stream.can_interrupt(False, 0))
        event = stream.listen(loud, True, "I was wondering")
        self.assertTrue(event["startle"])
        self.assertEqual(event["pause_reason"], "startle")
        self.assertTrue(stream.can_interrupt(True, 0))
        self.assertAlmostEqual(stream.attention_bearing, -90)
        for _ in range(8):
            self.assertFalse(stream.listen(loud)["redirect_attention"])
        self.assertTrue(.6 < stream.habituation["noise"] <= 1)
        stream.listen(loud*0)
        self.assertFalse(stream.listen(loud)["startle"])
        for _ in range(20):
            stream.listen(loud*0)
        self.assertTrue(stream.listen(loud)["startle"])

    def test_preference(self):
        stream = HearingStream()
        self.assertIsNone(stream.quietest_place())
        stream.listen(sound("market", 0, 1), place="market")
        stream.listen(sound("birds", 0, 9), place="garden")
        before = stream.noise_map["garden"]
        stream.listen(sound("birds", 0, 5), place="garden")
        self.assertLess(before, stream.noise_map["garden"])
        self.assertGreater(stream.quiet_preference("garden"), stream.quiet_preference("market"))
        self.assertEqual(stream.quietest_place(), "garden")
        background = sound("market", 0, 9)
        stream.listen(background + sound("Mira", 0, 0), place="room")
        self.assertAlmostEqual(stream.noise_map["room"], classify_signal(background)["level"])

    def test_conversation(self):
        stream = HearingStream()
        stream.learner.enroll("Mira", sound("Mira", 0, 1))
        line = "I saw a flower by the river"
        stream.listen(sound("birds", 0, 8), True, line, now_ms=100)
        event = stream.listen(sound("Mira", 3, 4), True, line, now_ms=1100)
        self.assertTrue(event["redirect_attention"])
        self.assertTrue(stream.interrupted)
        self.assertEqual(event["voice"], "Mira")
        self.assertEqual(event["pause_reason"], "speech")
        self.assertEqual(event["spoken_so_far"], "I saw a")
        self.assertEqual(event["pending_remainder"], "flower by the river")
        self.assertAlmostEqual(stream.attention_bearing, 36.87, places=2)

    def test_scores(self):
        scores = hearing_eval(7)
        self.assertEqual(json.loads(json.dumps(scores, allow_nan=False)), hearing_eval(7))
        for key in ("speaker_accuracy", "side_accuracy", "speech_vs_noise_acc"):
            self.assertGreater(scores[key], .9)
        self.assertLess(scores["mean_bearing_err_deg"], 5)
        self.assertLess(scores["mean_distance_err"], .3)
