import json
import unittest

import numpy as np

from src.alice import scene
from src.alice.slm.vision import (EFFORT_MODES, VisionStream, VisualLearner,
                              degrade_frame, evaluate_vision, extract_regions,
                              region_ground_truth)
from src.alice.world import World


class LiveVision(unittest.TestCase):
    def setUp(self):
        self.world = World(seed=0)
        self.frame = scene.view(self.world, (6, 5), 0)
        self.learner = VisualLearner()

    def test_effort(self):
        self.assertEqual(EFFORT_MODES, {"glance": (41, 16, 2), "normal": (81, 32, 1),
                                        "squint": (121, 48, 1)})
        stream = VisionStream()
        for effort, (w, h, _) in EFFORT_MODES.items():
            result = stream.step(self.world, (6, 5), 0, effort=effort)
            self.assertEqual((len(result["frame"]), len(result["frame"][0])), (h, w))
            self.assertEqual(stream.previous_rgb.shape, (h, w, 3))
            self.assertFalse(result["changed"])
            self.assertEqual(stream.step(self.world, (6, 5), 0)["effort"], effort)

    def test_weather(self):
        self.assertEqual(degrade_frame(self.frame), self.frame)
        night = degrade_frame(self.frame, light="night")
        rain = degrade_frame(self.frame, weather="rain", seed=3)
        self.assertEqual(rain, degrade_frame(self.frame, weather="rain", seed=3))
        self.assertNotEqual(rain, degrade_frame(self.frame, weather="rain", seed=4))
        for original, dark, wet in zip(self.frame, night, rain):
            for (d, rgb, name), (dn, low, n), (dr, _, r) in zip(original, dark, wet):
                self.assertEqual((d, name), (dn, n))
                self.assertEqual((d, name), (dr, r))
                self.assertLess(sum(low), sum(rgb))

    def test_sight_without_names(self):
        self.assertTrue(all(t["label"] == "unknown" for t in self.learner.recognise(self.frame)))
        self.learner.observe_and_learn(self.frame)
        for p, names in [((6, 5), {"market", "Jun", "apple"}),
                         ((0, 0), {"garden", "Mira", "flower"})]:
            self.learner.observe_and_learn(scene.view(self.world, p, 0))
            frame = scene.view(self.world, p, 13)
            # The third field is absent, so any access during sight fails.
            blank = [[pixel[:2] for pixel in row] for row in frame]
            actual = self.learner.recognise(blank)
            self.assertEqual(actual, self.learner.recognise(frame))
            regions = extract_regions(blank)
            self.assertEqual(len({r["features"].shape for r in regions}), 1)
            correct = {t["label"] for t, r in zip(actual, regions)
                       if t["label"] == region_ground_truth(frame, r)}
            self.assertTrue(names <= correct, correct)
            for r in regions:
                self.assertTrue(np.isfinite(r["features"]).all())

    def test_running_mean_and_memory(self):
        self.learner.observe_and_learn(self.frame)
        before = self.learner.prototypes["Jun"].copy()
        other = scene.view(self.world, (5, 5), 10)
        face = next(r for r in extract_regions(other) if region_ground_truth(other, r) == "Jun")
        self.learner.observe_and_learn(other)
        np.testing.assert_allclose(self.learner.prototypes["Jun"], (before+face["features"])/2)
        saved = json.dumps(self.learner.to_dict())
        restored = VisualLearner.from_dict(json.loads(saved))
        self.assertEqual(restored.recognise(other), self.learner.recognise(other))
        restored.observe_and_learn(other)
        self.assertEqual(restored.counts["Jun"], 3)
        self.assertEqual(self.learner.counts["Jun"], 2)

    def test_partial_and_unfamiliar(self):
        def patch(w, h, color):
            return [[(1., color, "cup")] * w for _ in range(h)]
        red = (200, 20, 10)
        self.learner.observe_and_learn(patch(4, 6, red))
        for frame in (patch(1, 6, red), patch(4, 1, red), patch(4, 6, (10, 20, 200))):
            found, = self.learner.recognise(frame)
            self.assertTrue(found["occluded"])
            self.assertEqual(found["label"], "unknown")

    def test_closed_passages(self):
        self.world.opened.append([3, 2])
        clear = scene.view(self.world, (4, 2), 180)
        self.learner.observe_and_learn(clear)
        self.assertIn("Sol", {t["label"] for t in self.learner.recognise(clear)})
        self.world.opened.clear()
        for pos, angle in [((4, 2), 180), ((4, 5), 180), ((8, 10), 0)]:
            frame = scene.view(self.world, pos, angle)
            for weather in ("clear", "rain"):
                found = self.learner.recognise(degrade_frame(frame, weather=weather))
                self.assertTrue(found)
                self.assertTrue(all(t["occluded"] and t["label"] == "unknown" for t in found))

    def test_rain_after_dark(self):
        stream = VisionStream()
        stream.step(self.world, (6, 5), 0, learn=True)
        for hour in range(100):
            self.world.hour = hour
            if self.world.conditions[:2] == ("night", "rain"):
                break
        self.assertEqual(self.world.conditions[:2], ("night", "rain"))
        result = stream.step(self.world, (4, 2), 180, seed=3)
        raw = scene.view(self.world, (4, 2), 180)
        self.assertEqual(result["frame"], degrade_frame(raw, "night", "rain", 3))
        self.assertEqual({t["label"] for t in result["detections"]}, {"unknown"})

    def test_turn_and_follow(self):
        stream = VisionStream()
        first = stream.step(self.world, (6, 5), -12, learn=True)
        self.assertEqual(first["attention"]["reason"], "face")
        self.assertGreater(first["attention"]["angle_offset_deg"], 0)
        key = next(k for k, t in stream.tracks.items() if t["label"] == "Jun")
        still = stream.step(self.world, (6, 5), -12)
        self.assertEqual(still["motion"], 0)
        turned = stream.step(self.world, (6, 5), 12)
        self.assertTrue(turned["changed"])
        self.assertEqual(stream.attention["reason"], "motion")
        self.assertEqual(stream.attention["target"], "Jun")
        self.assertLess(stream.attention["angle_offset_deg"], 0)
        self.assertLess(stream.tracks[key]["velocity_x"], 0)
        self.assertEqual(stream.tracks[key]["seen_count"], 3)
        self.assertEqual(first["tracks"][key]["age"], 1)
        stream.step(self.world, (4, 2), 180)
        self.assertNotIn(key, stream.tracks)
        self.assertEqual(stream.attention["reason"], "calm")

    def test_survey(self):
        results = evaluate_vision()
        self.assertEqual(json.loads(json.dumps(results)), evaluate_vision())
        for metric in ("novel_angle_acc", "moving_acc", "night_acc", "rain_acc"):
            self.assertGreater(results[metric], .6)
            self.assertLessEqual(results[metric], 1)
        self.assertGreaterEqual(results["prototypes"], 10)
        self.assertTrue(results["motion_detected"])
        self.assertEqual(results["track_continuity"], 1)
        self.assertEqual(results["occlusion_unknown_rate"], 1)
