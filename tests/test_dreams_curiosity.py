"""Tests for Items 13 (Dreams that consolidate) and 14 (Curiosity and boredom)."""
import unittest
from src.alice.mind import Mind
from src.alice.world import World
from src.alice.village import leaks
from src.alice.slm.consolidation import sleep_consolidation_eval


class DreamsAndCuriosityTests(unittest.TestCase):
    def test_sleep_replay_improves_next_day_recall_and_speech(self):
        res = sleep_consolidation_eval(seed=0)
        self.assertEqual(res["dream_leaks"], 0)
        self.assertGreater(res["replayed_count"], 0)
        self.assertGreater(res["recall_gain"], 0.0)
        self.assertGreater(res["recall_after"], res["recall_before"])
        self.assertGreater(res["speech_gain"], 0.5)
        self.assertLess(res["speech_loss_after"], res["speech_loss_before"])
        # Honest forgetting curve: replayed memories fade more slowly than unreplayed ones,
        # and both decay realistically over 1 -> 14 days
        fc = res["forgetting_curve"]
        self.assertGreater(fc["day_1"]["replayed"], fc["day_14"]["replayed"])
        self.assertGreater(fc["day_7"]["replayed"], fc["day_7"]["unreplayed"])

    def test_dream_draws_from_recent_episodes_and_bindings(self):
        m = Mind(clock=10000.0)
        m.experience("Mira sang softly by the garden path.", 0.6, ["Mira"])
        m.experience("Sol carried warm cedar to the bridge.", 0.5, ["Sol"])
        m.bindings.append({"place": "bridge", "touch": {"texture": "rough timber"}})
        dream = m.sleep()
        self.assertIn("Mira sang", dream)
        self.assertIn("rough timber", dream)
        self.assertEqual(leaks(dream), [])
        self.assertGreater(m.replay_stats["gain"], 0.0)

    def test_curiosity_questions_and_boredom_self_chosen_projects(self):
        w = World(seed=0)
        m = Mind(clock=5000.0)
        q1 = m.curiosity_question(world=w)
        q2 = m.curiosity_question(world=w)
        self.assertNotEqual(q1, q2)
        self.assertTrue(q1.endswith("?"))
        self.assertEqual(leaks(q1), [])
        self.assertEqual(leaks(q2), [])

        # Boredom sparks a self-chosen in-world project and relieves boredom
        m.boredom = 0.75
        p1 = m.choose_curiosity_project(world=w)
        self.assertIsNotNone(p1)
        self.assertEqual(leaks(p1["title"] + " " + p1["detail"]), [])
        self.assertLess(m.boredom, 0.75)

        m.boredom = 0.7
        p2 = m.choose_curiosity_project(world=w)
        self.assertIsNotNone(p2)
        self.assertNotEqual(p1["title"], p2["title"])
        self.assertEqual(len(m.curiosity_projects), 2)


if __name__ == "__main__":
    unittest.main()
