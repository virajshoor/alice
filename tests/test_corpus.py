import unittest

from src.alice.memory import Episode
from src.alice.mind import Mind
from src.alice.slm.corpus import balance_by_stage, build_corpus, corpus_stats, deduplicate
from src.alice.slm.data import SEED, originals
from src.alice.slm.growth import PROBES
from src.alice.village import leaks


class CorpusTests(unittest.TestCase):
    def setUp(self):
        m = self.mind = Mind()
        m.memory.episodes = [
            Episode("garden rain birds Mira apple#23", .4, ["Mira"], feeling="joyful"),
            Episode("  Sol said   hello", .1, ["Sol"], source="visit", feeling="sad"),
        ]
        m.route = ["0,0"]
        m.landmarks = {"0,0": dict(place="room"), "1,0": dict(place="shrine")}
        m.dialogue = [dict(speaker="Viraj", line="Hungry?", reply="A little.")]
        m.causes = [dict(line="I slept because I was tired.")]
        m.self_model.narrative = ["Long ago.", "Yesterday.", "Today."]
        m.dream = "I dreamed of snow."
        m.journal = [dict(story="We went fishing this week.")]
        m.questions = [dict(question="Who took my hat?")]
        m.exchanges = [dict(line="Welcome!", reply="Thanks.", guidance="Give it time.")]

    def test_infant(self):
        rows = build_corpus(self.mind, 0)
        self.assertIn(["episode/0/comfort", "Hello, Mira."], rows)
        self.assertIn(["episode/1/comfort", "I feel sad."], rows)
        self.assertIn(["comfort", "I am Alice."], rows)
        for tag, line in rows:
            self.assertTrue(tag.endswith("comfort"))
            self.assertLessEqual(len(line.split()), 4)
            self.assertNotIn("?", line)

    def test_child_grounding(self):
        rows = build_corpus(self.mind, 1)
        for row in [
            ["episode/0/experience", "It was raining at the garden. I heard birds."],
            ["episode/0/place", "Where are you? I am at the garden."],
            ["episode/0/person", "Who do you remember? I remember Mira."],
            ["episode/0/item", "What did you notice? I noticed the apple."],
            ["episode/1/visit", "Sol said hello."],
            ["episode/1/feeling", "How do you feel? I feel sad."],
            ["qa/place", "Where are you? I am at the room."],
            ["qa/name", "What is your name? I am Alice."],
            ["qa/need", f"What do you need most? I need {self.mind.drives.strongest()}."],
            ["dialogue", "Hungry? A little."],
            ["cause", self.mind.causes[0]["line"]],
            *originals(),
        ]:
            self.assertIn(row, rows)
        self.assertFalse(any("shrine" in line or "#" in line for tag, line in rows if tag.startswith(("episode/", "qa/"))))
        self.assertEqual(set(corpus_stats(rows)["by_source"]),
                         {"episode", "qa", "original", "dialogue", "cause"})

    def test_reflections(self):
        teen = build_corpus(self.mind, 2)
        adult = build_corpus(self.mind, 3)
        for row in [["dream", self.mind.dream], ["journal", self.mind.journal[0]["story"]],
                    ["question", "Who took my hat?"], ["exchange", "Welcome! Thanks."],
                    ["narrative", "Yesterday."], ["narrative", "Today."]]:
            self.assertIn(row, teen)
            self.assertIn(row, adult)
        for row in [["narrative", "Long ago."], ["exchange/guidance", "Give it time."],
                    *[["original/seed", s] for s in SEED]]:
            self.assertNotIn(row, teen)
            self.assertIn(row, adult)
        self.assertEqual(adult, build_corpus(self.mind, 3))
        self.assertEqual(adult, deduplicate(adult))

    def test_incremental(self):
        rows = build_corpus(self.mind, 3, start=1, include_history=False)
        self.assertIn(["episode/1/visit", "Sol said hello."], rows)
        self.assertFalse(any(tag.startswith("episode/0/") for tag, _ in rows))
        self.assertEqual(set(corpus_stats(rows)["by_source"]), {"episode", "qa", "original"})
        self.assertNotIn(["qa/place", "Where are you? I am at the room."], rows)

    def test_filters(self):
        unsafe = ["Before " + p.swapcase() + " After" for p in PROBES]
        unsafe += ["ＡＩ speaks.", "My system.", "A small  cup warms my hands.", "  "]
        rows = [["test", s] for s in unsafe]
        self.assertEqual(deduplicate(rows), [])
        self.assertEqual(balance_by_stage(rows), [])
        self.assertEqual(corpus_stats(rows)["total_lines"], 0)
        m = self.mind
        m.memory.episodes.extend(Episode(s, 0, ["GPT"], feeling="robot") for s in unsafe)
        m.dream = "A simulation."
        m.dialogue.append(dict(line="A small cup", reply="warms my hands."))
        m.self_model.narrative.extend(unsafe)
        for stage in range(4):
            for _, line in build_corpus(m, stage):
                self.assertEqual(leaks(line), [])
                for probe in PROBES:
                    self.assertNotIn(probe.casefold(), line.casefold())

    def test_dedup_and_stats(self):
        rows = [["a/1", "  Blue  sky!"], ["b", "BLUE SKY!"], ["a/2", "Sky and sea."]]
        self.assertEqual(deduplicate(rows), [["a/1", "Blue sky!"], rows[-1]])
        prior = corpus_stats(rows[:1])
        self.assertEqual(prior["new_vocab_count"], 2)
        self.assertEqual(corpus_stats(iter(rows), prior["vocabulary"]),
                         dict(total_lines=3, unique_lines=2, by_source={"a": 2, "b": 1},
                              vocab_size=4, new_vocab_count=2,
                              vocabulary=["and", "blue", "sea", "sky"]))

    def test_round_robin(self):
        rows = [["episode/0", "One"], ["episode/1", "Two"], ["episode/2", "Three"],
                ["dream", "Four"], ["original/a", "Five"], ["original/b", "Six"]]
        expected = [rows[i] for i in (0, 3, 4, 1, 5, 2)]
        self.assertEqual(balance_by_stage(rows), expected)
        for n in range(8):
            self.assertEqual(balance_by_stage(rows, n), expected[:n])
