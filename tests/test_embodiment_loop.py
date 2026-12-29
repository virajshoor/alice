"""Tests for Item 9: Multimodal binding and one continuous concurrent embodiment loop."""
import time
import unittest
from src.alice.world import World
from src.alice.body import Body
from src.alice.affect import Affect
from src.alice.mind import Mind
from src.alice.touch import TouchSense
from src.alice.loop import EmbodimentLoop, MultimodalMemory, LATENCIES_MS
from src.alice.village import leaks


class EmbodimentLoopTests(unittest.TestCase):
    def test_touch_during_speech_registers_mid_sentence(self):
        w = World(seed=0)
        m = Mind()
        b = Body()
        loop = EmbodimentLoop(w, body=b, affect=m.affect, mind=m)
        loop.start_speaking("I walked across the quiet village lane toward the bridge today.")

        # Emit first speech chunk
        loop.step_ms(60)
        self.assertTrue(loop.is_speaking)
        self.assertEqual(len(loop.spoken_chunks), 1)

        # Inject a warm touch mid-sentence
        ev = loop.touch.feel_held("Mira", "room", time_ms=loop.now_ms)
        loop.inject_touch(ev)
        loop.run_for_ms(300, dt_ms=10)

        self.assertEqual(len(loop.touch_reactions), 1)
        self.assertTrue(loop.touch_reactions[0]["mid_sentence"])
        spoken = loop.spoken_text()
        self.assertIn("Warm hand, Mira", spoken)
        self.assertEqual(leaks(spoken), [])
        # Verify touch timestamp occurred strictly between first and last speech chunks
        t_touch = loop.touch_reactions[0]["time_ms"]
        self.assertGreater(t_touch, loop.spoken_chunks[0][0])
        self.assertLess(t_touch, loop.spoken_chunks[-1][0])

    def test_sound_during_vision_redirects_attention_and_interrupts_speech(self):
        w = World(seed=0)
        b = Body(x=5, y=3, facing=0)
        loop = EmbodimentLoop(w, body=b)
        initial_gaze = loop.gaze_angle

        # Run vision first
        loop.step_ms(60)
        self.assertIn("vision", [t["modality"] for t in loop.trace])

        # Start speaking, then inject a voice from the right (+45 deg)
        loop.start_speaking("The morning bridge looks steady and clear across the river.")
        loop.step_ms(50)
        self.assertTrue(loop.is_speaking)

        loop.inject_sound({
            "kind": "speech",
            "speaker": "Sol",
            "source": "Sol",
            "bearing_deg": 45.0,
            "words": "Alice, wait a moment.",
        })
        loop.run_for_ms(120, dt_ms=10)

        self.assertEqual(loop.attention["modality"], "hearing")
        self.assertEqual(loop.attention["source"], "Sol")
        self.assertNotEqual(loop.gaze_angle, initial_gaze)
        self.assertTrue(loop.interrupted)
        self.assertTrue(len(loop.pending_speech) > 0)
        self.assertEqual(loop.current_plan, "listen first, then finish speaking")

    def test_body_state_changes_reply_and_plan(self):
        w = World(seed=0)
        b = Body()
        b.hunger = 0.85
        loop = EmbodimentLoop(w, body=b)
        loop.start_speaking("I am walking to the garden.")
        loop.run_for_ms(300, dt_ms=10)
        self.assertIn("eat soon", loop.spoken_text())
        self.assertEqual(loop.current_plan, "find food")

    def test_multimodal_binding_cross_modal_recall(self):
        m = Mind()
        mem = MultimodalMemory(m.bindings)
        ts = TouchSense()
        w = World(seed=0)
        # Episode 1: At the river, hear the river, see bridge and tree, feel cold water
        mem.bind(
            time_ms=100,
            place="river",
            sight=["bridge", "river", "tree"],
            sound={"kind": "noise", "source": "river", "bearing_deg": 15.0},
            touch=ts.feel_place(w, (6, 2), time_ms=100),
            body={"warmth": 0.45},
            affect={"label": "calm"},
            words="The river sounds steady by the bridge.",
        )
        # Episode 2: At market, see cup, feel glazed clay, hear Pia naming the cup
        mem.bind(
            time_ms=200,
            place="market",
            sight=["cup", "market", "Pia"],
            sound={"kind": "speech", "speaker": "Pia", "source": "Pia"},
            touch=ts.feel_hold("cup", "market", world=w, time_ms=200),
            body={"holding": "cup"},
            affect={"label": "content"},
            words="Pia handed me a glazed cup.",
        )

        # Hear the river -> picture it
        pictured = mem.picture_from_sound("river")
        self.assertIsNotNone(pictured)
        self.assertEqual(pictured["place"], "river")
        self.assertIn("bridge", pictured["sight"])

        # See the cup -> name it & recall texture/words
        named = mem.name_from_sight("cup")
        self.assertIsNotNone(named)
        self.assertEqual(named["name"], "cup")
        self.assertEqual(named["texture"], "glazed clay")
        self.assertIn("cup", named["words"])

        # Feel glazed clay -> recall market episode
        touched = mem.recall_from_touch("glazed clay")
        self.assertIsNotNone(touched)
        self.assertEqual(touched["place"], "market")
        self.assertIn("cup", touched["sight"])

        # Synced into Mind.bindings for persistence
        self.assertEqual(len(m.bindings), 2)

    def test_live_threaded_concurrency_non_blocking(self):
        w = World(seed=0)
        b = Body()
        loop = EmbodimentLoop(w, body=b)
        loop.start_speaking("Every morning the garden wakes slowly in the village sun.")
        loop.start_live(tick_ms=10)
        try:
            time.sleep(0.03)
            loop.inject_touch(loop.touch.feel_contact("Pia", "garden", texture="warm hand"))
            time.sleep(0.03)
            loop.inject_sound({"kind": "noise", "source": "birds", "bearing_deg": -30.0, "redirect_attention": True})
            time.sleep(0.18)
        finally:
            loop.stop_live()

        modalities = {t["modality"] for t in loop.trace}
        self.assertTrue({"touch", "hearing", "vision", "speech"}.issubset(modalities))
        self.assertGreaterEqual(len(loop.touch_reactions), 1)
        self.assertEqual(LATENCIES_MS["touch"], 20)

    def test_full_multimodal_stream_with_real_vision_and_hearing(self):
        from src.alice.slm.vision import VisionStream, VisualLearner
        from src.alice.slm.acoustic import VoiceLearner, sound
        from src.alice.hearing import HearingStream
        from src.alice.scene import view

        w = World(seed=0)
        v_learner = VisualLearner()
        v_learner.observe_and_learn(view(w, (5, 5), 0))
        vision = VisionStream(v_learner, effort="glance")

        h_learner = VoiceLearner()
        h_learner.enroll("Mira", sound("Mira", 0.0, 2.0))
        hearing = HearingStream(h_learner)

        m = Mind()
        b = Body(x=5, y=5, facing=0)
        loop = EmbodimentLoop(w, body=b, affect=m.affect, mind=m, vision=vision, hearing=hearing)
        loop.start_speaking("I can see the village market stall from the lane.")
        loop.step_ms(60)
        # Real stereo audio of Mira speaking from the right interrupts speech and turns gaze
        loop.inject_sound(sound("Mira", 2.0, 1.0))
        loop.run_for_ms(120, dt_ms=10)
        self.assertTrue(loop.interrupted)
        self.assertEqual(loop.last_sound.get("voice"), "Mira")
        self.assertEqual(loop.attention["modality"], "hearing")
        self.assertEqual(loop.attention["source"], "Mira")
        self.assertGreater(len(m.bindings), 0)


if __name__ == "__main__":
    unittest.main()
