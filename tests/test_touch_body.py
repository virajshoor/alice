"""Tests for Item 8: Touch, body interoception, and real-time affect/body speech colouring."""
import unittest
from src.alice.world import World
from src.alice.body import Body
from src.alice.affect import Affect
from src.alice.touch import TouchSense, TouchEvent
from src.alice.village import leaks


class TouchBodyTests(unittest.TestCase):
    def test_touch_textures_temperature_and_bump_signal(self):
        w = World(seed=0)
        ts = TouchSense()
        e_room = ts.feel_place(w, (0, 0), time_ms=10)
        self.assertEqual(e_room.texture, "smooth wood")
        self.assertEqual(e_room.damage_signal, 0.0)

        e_bump = ts.feel_bump("wall", "room", world=w, time_ms=20)
        self.assertEqual(e_bump.kind, "bump")
        self.assertGreater(e_bump.damage_signal, 0.0)
        self.assertGreater(e_bump.pressure, 0.5)
        self.assertEqual(leaks(e_bump.summary()), [])

        e_held = ts.feel_held("Mira", "room", time_ms=30)
        self.assertEqual(e_held.held_by, "Mira")
        self.assertGreater(e_held.temperature, 0.6)
        self.assertEqual(leaks(e_held.summary()), [])

    def test_body_interoception_and_speech_modulation(self):
        w = World(seed=0)
        b = Body()
        # Walking increases hunger, tiredness, exertion
        self.assertTrue(b.act("walk", w))
        self.assertGreater(b.hunger, 0.15)
        self.assertGreater(b.exertion, 0.0)
        self.assertGreater(b.tiredness, 0.10)

        # Bumping a wall updates balance and protective damage signal (never suffering)
        b.facing = 2  # face west back toward room or north toward wall
        b.x, b.y, b.facing = 0, 0, 3  # north is out of bounds/wall
        self.assertFalse(b.act("walk", w))
        self.assertGreater(b.damage_signal, 0.0)
        self.assertLess(b.balance, 1.0)
        mod = b.speech_modulation()
        self.assertIn("careful", mod["cues"])

        # Body state changes spoken reply in real time
        a = Affect()
        base = "I walked by the well."
        careful_reply = a.colour_speech(base, body=b)
        self.assertNotEqual(careful_reply, base)
        self.assertIn("Careful", careful_reply)
        self.assertEqual(leaks(careful_reply), [])

        # Rest recovers damage_signal, balance, tiredness
        b.act("rest", w)
        b.damage_signal = 0.0
        b.balance = 1.0
        b.hunger = 0.8
        hungry_reply = a.colour_speech(base, body=b)
        self.assertIn("eat soon", hungry_reply)
        self.assertEqual(leaks(hungry_reply), [])

    def test_holding_and_being_held(self):
        w = World(seed=0)
        b = Body()
        ts = TouchSense()
        b.apply_touch(ts.feel_hold("cup", "market", world=w))
        self.assertEqual(b.holding, "cup")
        warm_before = b.warmth
        b.apply_touch(ts.feel_held("Mira", "room"))
        self.assertEqual(b.held_by, "Mira")
        self.assertGreaterEqual(b.warmth, warm_before)


if __name__ == "__main__":
    unittest.main()
