import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.alice import longitudinal as module
from src.alice.longitudinal import DailySession, longitudinal_eval, longitudinal_report
from src.alice.village import leaks


class LongitudinalTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "life.json"
        self.session = DailySession(self.path, keep_backups=2)

    def test_restart(self):
        self.session.life.mind.exchanges.append({"act": "refuse"})
        first = self.session.run_day()
        self.assertEqual(first["refusals"], 1)
        self.assertGreater(first["episodes"], 0)
        resumed = DailySession(self.path)
        self.assertEqual(resumed.status(), self.session.status())
        second = resumed.run_day()
        self.assertEqual(second["day"], 2)
        self.assertGreater(second["lived_hours"], first["lived_hours"])
        self.assertEqual(second["refusals"], 1)

    def test_invalid_save(self):
        self.path.write_text("{")
        with self.assertRaises(ValueError):
            DailySession(self.path)

    def test_backups(self):
        for _ in range(4):
            self.session.run_day(steps=1)
        directory = self.path.parent / "life_backups"
        self.assertEqual(sorted(p.name for p in directory.iterdir()),
                         ["day_0003.json", "day_0004.json"])
        self.assertEqual((directory / "day_0004.json").read_bytes(), self.path.read_bytes())

    def test_journal(self):
        path = self.path.with_suffix(".journal.jsonl")
        self.assertEqual(longitudinal_report(path)["days"], 0)
        rows = [self.session.run_day(train=True) for _ in range(2)]
        self.assertEqual([json.loads(line) for line in path.read_text().splitlines()], rows)
        report = longitudinal_report(path)
        self.assertEqual((report["days"], report["first_day"], report["last_day"]), (2, 1, 2))
        self.assertEqual(report["vocab_start"], rows[0]["vocab_size"])
        self.assertEqual(report["vocab_end"], rows[-1]["vocab_size"])
        self.assertEqual(report["latest_taste"], rows[-1]["taste"])
        self.assertEqual(sum(report["mood_counts"].values()), 2)
        self.assertEqual(report["trust_trajectories"]["Mira"],
                         [row["trust"]["Mira"] for row in rows])
        self.assertIn("Vocabulary", report["markdown"])
        self.assertFalse(leaks(report["markdown"]))

    def test_admin_reset(self):
        self.session.run_day()
        saved = self.path.read_bytes()
        for denied in (False, 1):
            with self.assertRaises(PermissionError):
                self.session.admin_reset(admin=denied)
        result = self.session.admin_reset(admin=True)
        self.assertTrue(result["reset"])
        self.assertTrue(result["warning"])
        self.assertFalse(leaks(result["warning"]))
        self.assertFalse(self.path.exists())
        self.assertEqual(self.session.life.lived_hours, 0)
        self.assertEqual((self.session.backup_dir / "day_0001.json").read_bytes(), saved)

    def test_eval(self):
        result = longitudinal_eval(days=7)
        self.assertEqual(result, longitudinal_eval(days=7))
        self.assertTrue(result["continuous_after_restart"])
        self.assertEqual(result["backups_kept"], 3)
        self.assertEqual(result["journal_entries"], 7)
        self.assertEqual(result["leak_hits"], 0)

    def test_no_numpy(self):
        for node in ast.walk(ast.parse(Path(module.__file__).read_text())):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotEqual(alias.name.split(".")[0], "numpy")
            elif isinstance(node, ast.ImportFrom):
                self.assertNotEqual((node.module or "").split(".")[0], "numpy")
