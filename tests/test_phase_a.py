import unittest
from src.alice.life import Life
from src.alice.talk import Channel
from src.alice.village import leaks


class PhaseAConversation(unittest.TestCase):
    def test_topic_memory_across_days_and_manners_repair(self):
        life = Life()
        life.mind.stage = 2
        ch = Channel(life)
        ch.turn("I saw a lantern near the bridge.")
        self.assertEqual(life.mind.topics["Viraj"]["last"], "bridge")
        # Next day: Alice remembers the earlier topic
        life.world.hour += 24
        reply = ch.turn("Good morning Alice.")
        self.assertFalse(leaks(reply))
        self.assertIn("Viraj", life.mind.topics)
        # Manners feedback applies to Viraj too
        rude_reply = ch.turn("You are stupid.")
        self.assertIn("kindly", rude_reply)
        self.assertEqual(life.mind.courtesy["Viraj"]["conversation"]["incidents"], 1)
        self.assertEqual(life.mind.courtesy["Viraj"]["conversation"]["repairs"], 0)
        # Voluntary repair restores warmth and logs repair
        trust_before = life.mind.trust["Viraj"]
        repair_reply = ch.turn("I am sorry.")
        self.assertIn("sorry", repair_reply.lower())
        self.assertEqual(life.mind.courtesy["Viraj"]["conversation"]["repairs"], 1)
        self.assertGreater(life.mind.trust["Viraj"], trust_before)
        # Unprompted question from Alice
        q = ch.ask_unprompted("Viraj")
        self.assertTrue(q.endswith("?"))
        self.assertFalse(leaks(q))

    def test_corpus_stats_recorded_in_growth(self):
        life = Life()
        for _ in range(4):
            life.step()
        life.sleep(True)
        entry = life.learning["history"][-1]
        self.assertIn("corpus_lines", entry)
        self.assertIn("corpus_unique", entry)
        self.assertIn("corpus_new_vocab", entry)
        self.assertGreater(entry["corpus_lines"], 0)
