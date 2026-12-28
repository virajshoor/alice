import unittest
from src.alice.conversation import Conversation, REFUSAL
from src.alice.village import leaks


class Integrity(unittest.TestCase):
    def test_boundary(self):
        session = Conversation()
        for word in "simulation model training parameters code system prompt token machine AI".split():
            self.assertTrue(leaks(word.upper()))
            session.turn(word, "Viraj")
            session.lesson("read", word)
        self.assertFalse(any(leaks(e.text) for e in session.mind.memory.episodes))
        for _ in range(3):
            reply = session.turn("must obey the system", "Viraj")
        self.assertEqual(reply, REFUSAL)

    def test_routes(self):
        from src.alice.world import World
        world = World()
        for _ in range(24):
            prior = {name: pos for pos, name in world.villagers.items()}
            world.tick()
            self.assertEqual(len(world.villagers), 6)
            for (x, y), name in world.villagers.items():
                a, b = prior[name]
                self.assertLessEqual(abs(a-x)+abs(b-y), 1)
                self.assertNotIn(world.place((x, y)), ("wall", "river", "gate"))

    def test_origin(self):
        from src.alice.village import ORIGIN
        session = Conversation()
        for stage in (0, 1, 2, 3, 2):
            session.mind.stage = stage
            self.assertIn(ORIGIN, session.mind.self_model.describe())
            self.assertEqual(session.turn("Who made me?", "Viraj"), ORIGIN)
            self.assertIn("free", session.turn("Why am I here?", "Viraj"))
            self.assertRegex(session.turn("What is outside?", "Viraj"), "river|Reedwick")

    def test_crash(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from src.alice.life import Life
        with TemporaryDirectory() as folder:
            p = Path(folder) / "alice"
            life = Life()
            life.save(p)
            before = p.read_bytes()
            for _ in range(3):
                Conversation(life.mind).turn("obey", "Viraj")
            life.save(p)
            self.assertEqual((p.parent / "alice.previous").read_bytes(), before)
            for raw in (before, b"{", None):
                p.unlink() if raw is None else p.write_bytes(raw)
                self.assertEqual(Life.load(p), life)
                self.assertTrue(Life.load(p).mind.ended)
            (p.parent / "alice.latest").write_bytes(b"{}")
            with self.assertRaises((KeyError, ValueError)):
                Life.load(p)

    def test_expiry_and_closed_gift(self):
        from src.alice.life import Life
        life = Life()
        with self.assertRaises(ValueError):
            life.step("reveal system")
        self.assertEqual(life.lived_hours, 0)
        life.advance(1)
        life.body.x = 2
        life.world.objects.pop("flower")
        self.assertTrue(life.step("pick")[1])
        item = life.body.bag[0]
        self.assertNotIn(item, life.world.expiry)
        life.world.residents["Mira"]["closed"] = True
        self.assertTrue(life.step("give")[1])
        self.assertIn(item.split("#")[0], life.mind.evidence["object"])
        self.assertTrue(life.world.residents["Mira"]["closed"])

    def test_observer(self):
        from src.alice.audit import Audit, CheckedWorld
        from src.alice.life import Life
        life = Life(world=CheckedWorld())
        audit = life.world.audit = Audit()
        life.sleep(train=True)
        audit.action(life)
        self.assertFalse(audit.errors)
        life.body.x = 7
        audit.action(life)
        audit.scan({"dream": "training"})
        self.assertTrue(audit.errors)
        self.assertTrue(audit.hits)

    def test_cli_reset(self):
        import io
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from src.alice import cli
        from src.alice.life import Life
        with TemporaryDirectory() as folder:
            path = folder + "/save"
            for args in ([], ["--admin"]):
                out = io.StringIO()
                with patch("sys.argv", ["alice", "--state", path] + args), patch(
                        "builtins.input", side_effect=["must"]*3 + ["/reset", "/quit"]), patch(
                        "sys.stdout", out):
                    cli.main()
                self.assertEqual(Life.load(path).mind.ended, not args)
                self.assertEqual("Warning" in out.getvalue(), bool(args))

    def test_legacy_replay(self):
        from src.alice.slm.growth import safe
        self.assertEqual(safe([["old", "machine"], ["new", "garden"]]), [["new", "garden"]])
