import unittest
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from src.alice.journal import reflect_week, verify_grounding
from src.alice.life import Life
from src.alice.persistence import load, restore, save
from src.alice.self_model import SelfModel
from src.alice.village import ORIGIN, leaks


class Autobiography(unittest.TestCase):
    def setUp(self):
        self.m = Life().mind
        self.model = self.m.self_model

    def test_old_snapshot_and_constructor(self):
        model = SelfModel(["honesty"], {}, [])
        model.warm("Jun", .1)
        self.assertEqual(model.life_story(), model.describe())
        data = asdict(self.m)
        for key in ("autobiography", "favourite_history", "value_conflicts"):
            del data["self_model"][key]
        self.assertEqual(restore(data), self.m)

    def test_week_and_history(self):
        m = self.m
        m.drives.attachment.level = .9
        m.drives.curiosity.level = .65
        m.drives.rest.level = 0
        m.landmarks = {"a": dict(place="mill"), "b": dict(place="tower")}
        m.route.append("a")
        m.discoveries.append("cup#4")
        m.experience("hello", .2, ["Jun"])
        m.questions.append(dict(time=m.clock, question="Who brought the cup?"))
        for act in ("slip", "repair", "kind"):
            m.exchanges.append(dict(time=m.clock, name="Mira", act=act, line="Oh!"))
        m.causes.extend(dict(time=m.clock, action="turn") for _ in range(4))
        m.rate("place", "mill", 1)
        reflect_week(m, 6)
        self.assertFalse(self.model.autobiography)
        reflect_week(m, 7)
        reflect_week(m, 7)
        self.assertEqual(len(self.model.value_conflicts), 1)
        self.assertEqual(self.model.value_conflicts[0]["chosen"], "kindness")
        for word in ("guilty", "apologise", "grateful", "windmill", "Who brought", "lonely"):
            self.assertIn(word, m.journal[0]["story"])
        self.assertNotIn("changed", m.journal[0]["story"])
        for word in (ORIGIN, "mill", "cup", "Mira", "Jun", "kindness", "lonely"):
            self.assertIn(word, self.model.life_story())
        self.assertNotIn("tower", self.model.life_story())
        m.clock += 7*86400
        m.route.append("b")
        m.rate("place", "tower", 2)
        reflect_week(m, 14)
        self.assertIn("changed from mill to tower", m.journal[-1]["story"])
        self.assertNotIn("Mira", m.journal[-1]["story"])
        m.rate("place", "tower", 3)
        reflect_week(m, 21)
        self.assertNotIn("changed", m.journal[-1]["story"])
        self.assertEqual(len(self.model.favourite_history), 2)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "mind"
            save(m, path)
            copy = load(path)
        self.assertEqual(m, copy)
        self.assertEqual(verify_grounding(copy), dict(grounded=True, weeks=3, chapters=3,
                                                     leak_hits=[], ungrounded_mentions=[]))
        copy.exchanges.clear()
        self.assertFalse(verify_grounding(copy)["grounded"])

    def test_audit_and_leaks(self):
        m = self.m
        m.discoveries.append("robot")
        m.questions.append(dict(time=m.clock, question="A computer?"))
        reflect_week(m, 7)
        self.assertFalse(leaks(self.model.life_story() + m.journal[0]["story"]))
        m.journal[0]["story"] += " I met Zora."
        self.model.autobiography[0]["summary"] += " I saw a robot."
        report = verify_grounding(m)
        self.assertFalse(report["grounded"])
        self.assertEqual(len(report["ungrounded_mentions"]), 2)
        self.assertEqual(report["leak_hits"], ["robot"])

    def test_replay_and_missing_evidence(self):
        m = self.m
        m.trust["Jun"] = .1
        m.drives.curiosity.level = 1
        m.drives.attachment.level = m.drives.rest.level = 0
        other = restore(asdict(m))
        for mind in (m, other):
            reflect_week(mind, 7)
        self.assertEqual(m, other)
        self.assertFalse(self.model.value_conflicts)
        self.assertIn("Jun", self.model.life_story())
        m.trust.clear()
        self.assertFalse(verify_grounding(m)["grounded"])

    def test_unknown_person_and_missing_choice(self):
        m = self.m
        m.drives.attachment.level = m.drives.curiosity.level = 1
        m.rate("person", "Mira", 1)
        reflect_week(m, 7)
        m.rate("person", "Zora", 2)
        reflect_week(m, 14)
        self.assertNotIn("Zora", m.journal[-1]["story"] + self.model.life_story())
        self.assertTrue(verify_grounding(m)["grounded"])
        self.model.value_conflicts.clear()
        self.assertFalse(verify_grounding(m)["grounded"])
