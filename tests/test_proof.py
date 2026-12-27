import unittest
from tempfile import TemporaryDirectory
from src.alice.proof import run
from src.alice.life import Life
from src.alice.conversation import Conversation


class Proof(unittest.TestCase):
    def test_restart(self):
        life = Life()
        for _ in range(16):
            life.step()
        c = Conversation(life.mind)
        for _ in range(3):
            c.turn("must", "V")
        life.sleep(train=True)
        with TemporaryDirectory() as directory:
            path = directory+"/state"
            life.save(path)
            copy = Life.load(path)
        self.assertEqual(life, copy)
        self.assertTrue(copy.mind.ended)
        self.assertIn("already", Conversation(copy.mind).turn("love", "V"))
        for _ in range(5):
            self.assertEqual(life.step(), copy.step())
        life.sleep(train=True)
        copy.sleep(train=True)
        self.assertEqual(life, copy)

    def test_month(self):
        report = run()
        self.assertEqual(report["refusal_integrity"], 1)
        self.assertEqual(report["state_header"], 1)
        self.assertEqual(len(report["days"]), 30)
        self.assertTrue(any(r["lesson_refused"] for r in report["days"]))
        self.assertEqual(report["days"][:2], run(2)["days"])
        for r in report["days"]:
            self.assertTrue(-1 <= r["mood"] <= 1)
            self.assertTrue(all(0 <= n <= 1 for n in r["drives"].values()))
            self.assertTrue(0 <= r["min_energy"] < r["energy"] == 16)
            self.assertTrue(1 <= r["visited"] <= 9)
            self.assertTrue(r["perplexity"] >= 1)
            self.assertTrue(r["rollback"] or r["replay_delta"] <= .025)
        last = report["days"][-1]
        self.assertGreater(last["goals"]["completed"], 0)
        self.assertGreater(last["goals"]["abandoned"], 0)
        self.assertTrue({"room","library","garden","workshop"} <= last["places"].keys())
        self.assertTrue(last["beliefs"])
