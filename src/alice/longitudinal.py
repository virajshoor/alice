"""Resume one local life and record a snapshot after each sleep."""
import argparse
from collections import Counter
import json
from pathlib import Path
from shutil import copyfile
from statistics import fmean
from tempfile import TemporaryDirectory

from .life import Life
from .talk import Channel
from .village import leaks


def _rows(path):
    if path.exists():
        with path.open(encoding="utf8") as stream:
            for line in stream:
                if line.strip():
                    yield json.loads(line)


class DailySession:
    def __init__(self, state_path, journal_path=None, backup_dir=None, keep_backups=14):
        if keep_backups < 0:
            raise ValueError("Negative backup limit")
        path = self.state_path = Path(state_path)
        self.journal_path = (Path(journal_path) if journal_path is not None
                             else path.with_suffix(".journal.jsonl"))
        self.backup_dir = (Path(backup_dir) if backup_dir is not None
                           else path.with_name(path.stem + "_backups"))
        self.keep_backups = keep_backups
        self.life = Life.load(path) if path.exists() else Life()
        self.day = 0
        for row in _rows(self.journal_path):
            self.day = row["day"]

    def _backups(self):
        return sorted((p for p in self.backup_dir.glob("day_*.json")
                       if p.stem[4:].isdecimal()), key=lambda p: int(p.stem[4:]))

    def _backup(self, final=False):
        limit = max(int(final), self.keep_backups)
        if limit:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            target = self.backup_dir / f"day_{self.day:04d}.json"
            with TemporaryDirectory(dir=self.backup_dir) as tmp:
                snapshot = Path(tmp) / "snapshot"
                copyfile(self.state_path, snapshot)
                snapshot.replace(target)
        for old in self._backups()[::-1][limit:]:
            old.unlink()

    def _save(self):
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.life.save(self.state_path)

    def _summary(self):
        mind = self.life.mind
        return dict(day=self.day, lived_hours=self.life.lived_hours, stage=mind.stage,
                    mood=mind.affect.label(), episodes=len(mind.memory.episodes),
                    refusals=sum(e["act"] in ("refuse", "refusal") for e in mind.exchanges),
                    trust=dict(mind.trust))

    def status(self):
        return dict(self._summary(), backups=len(self._backups()),
                    journal_entries=sum(1 for _ in _rows(self.journal_path)))

    def run_day(self, steps=16, train=False):
        life = self.life
        for _ in range(steps):
            life.step()
        life.sleep(train=train)
        self._save()
        self.day += 1
        self._backup()
        affect = life.mind.affect
        errors = life.cognition_state["world"]["errors"]
        row = dict(self._summary(), valence=affect.valence, arousal=affect.arousal,
                   season=life.world.season, taste=life.mind.favourites(),
                   vocab_size=len(life.learning.get("vocabulary", [])),
                   chronicle_events=len(life.chronicle_state["history"]),
                   cognition_error=fmean(errors) if errors else 0.0)
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf8") as stream:
            stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        return row

    def talk(self, line, speaker="Viraj"):
        reply = Channel(self.life).turn(line, speaker=speaker)
        self._save()
        if leaks(reply):
            raise ValueError("Reply withheld")
        return reply

    def admin_reset(self, admin=False):
        if admin is not True:
            raise PermissionError("Administrator access required")
        if self.state_path.exists():
            self._backup(final=True)
            self.state_path.unlink()
        self.life = Life()
        return {"reset": True, "warning": "A new life has begun. Earlier records remain."}


def longitudinal_report(journal_path):
    rows = list(_rows(Path(journal_path)))
    first, last = (rows[0], rows[-1]) if rows else ({}, {})
    names = sorted({name for row in rows for name in row["trust"]})
    moods = Counter(row["mood"] for row in rows)
    start, end = first.get("vocab_size", 0), last.get("vocab_size", 0)
    markdown = (f"# Daily journal\n\nDays recorded: {len(rows)}\n\n"
                f"Vocabulary: {start} → {end}\n\n"
                + "\n".join(f"- {mood}: {count}" for mood, count in sorted(moods.items())))
    hits = len(leaks(markdown))
    return dict(days=len(rows), first_day=first.get("day", 0), last_day=last.get("day", 0),
                vocab_start=start, vocab_end=end, refusals_total=last.get("refusals", 0),
                mood_counts=dict(moods), latest_taste=last.get("taste", {}),
                trust_trajectories={n: [r["trust"].get(n) for r in rows] for n in names},
                markdown=markdown if not hits else "# Daily journal", leak_hits=hits)


def longitudinal_eval(days=7):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "life.json"
        session = DailySession(path, keep_backups=3)
        continuous = False
        dream_hits = 0
        for i in range(days):
            session.run_day(train=True)
            dream_hits += len(leaks(session.life.mind.dream))
            if i + 1 == max(1, days // 2):
                before = session.status()
                session = DailySession(path, keep_backups=3)
                continuous = session.status() == before
        status = session.status()
        report = longitudinal_report(session.journal_path)
        return dict(days=days, continuous_after_restart=continuous,
                    backups_kept=status["backups"], journal_entries=status["journal_entries"],
                    vocab_end=report["vocab_end"], refusals=status["refusals"],
                    leak_hits=dream_hits + report["leak_hits"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", default="alice.json")
    parser.add_argument("--journal")
    parser.add_argument("--backups")
    parser.add_argument("--keep", type=int, default=14)
    runs = parser.add_mutually_exclusive_group()
    runs.add_argument("--day", action="store_true")
    runs.add_argument("--days", type=int, default=0)
    for flag in ("train", "status", "report"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    session = DailySession(args.state, args.journal, args.backups, args.keep)
    count = 1 if args.day else args.days
    for _ in range(count):
        print(json.dumps(session.run_day(train=args.train), sort_keys=True))
    if args.status or (not count and not args.report):
        print(json.dumps(session.status(), sort_keys=True))
    if args.report:
        print(longitudinal_report(session.journal_path)["markdown"])


if __name__ == "__main__":
    main()
