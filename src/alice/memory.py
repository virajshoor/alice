"""Ranked episodic memory and recurring word frequencies."""
import re
from collections import Counter
from dataclasses import dataclass, field
from time import time as clock


def words(text: str) -> set[str]:
    """Count each word once per episode."""
    return set(re.findall(r"\w+", text.casefold()))


@dataclass
class Episode:
    """A dated event with signed appraisal and retention strength."""
    text: str
    valence: float
    people: list[str]
    time: float = field(default_factory=clock)
    source: str = "experience"
    feeling: str = "unknown"
    strength: float = 1.0
    replays: int = 0

    @property
    def salience(self) -> float:
        """Intensity regardless of sign."""
        return abs(self.valence)


@dataclass
class Memory:
    """Keep original episodes alongside derived beliefs."""
    episodes: list[Episode] = field(default_factory=list)
    beliefs: dict[str, float] = field(default_factory=dict)

    def retention(self, event: Episode, now: float | None = None) -> float:
        """Honest forgetting curve: unreplayed memories fade faster than replayed ones."""
        now = clock() if now is None else now
        age_days = max(0.0, (now - event.time) / 86400.0)
        # Half-life starts at 3.5 days unreplayed and grows with sleep replays & salience.
        half_life = 3.5 * (1.0 + 1.6 * event.replays) * (1.0 + 0.5 * event.salience)
        return round(min(1.0, event.strength * (0.5 ** (age_days / half_life))), 4)

    def recall(self, query: str, limit: int = 3, now: float | None = None) -> list[Episode]:
        """Allow unrelated strong episodes into the ranking, weighted by consolidation."""
        now = clock() if now is None else now
        cues = words(query)
        ranked = []
        for event in self.episodes:
            overlap = len(cues & words(event.text))
            if overlap or event.salience > .7:
                age = max(0., now - event.time)
                replay_boost = 0.35 * max(0.0, event.strength - 1.0)
                score = overlap + event.salience + .5 ** (age / 1209600) + replay_boost
                ranked.append((score, event))
        ranked.sort(key=lambda pair: pair[0], reverse=True)
        return [event for _, event in ranked[:limit]]

    def replay(self, now: float | None = None, max_items: int = 6) -> dict:
        """Sleep replay consolidates recent salient episodes and measures recall gain."""
        now = clock() if now is None else now
        recent = [e for e in self.episodes[-48:] if e.source == "experience"]
        if not recent:
            return {"replayed": 0, "before_retention": 0.0, "after_retention": 0.0, "gain": 0.0, "scenes": []}
        ranked = sorted(recent, key=lambda e: -(e.salience + (0.2 if now - e.time < 86400 else 0.0)))
        chosen = []
        seen = set()
        for ep in ranked:
            if ep.text not in seen:
                seen.add(ep.text)
                chosen.append(ep)
            if len(chosen) >= max_items:
                break
        next_day = now + 86400.0
        before = sum(self.retention(e, next_day) for e in chosen) / len(chosen)
        for ep in chosen:
            ep.replays += 1
            ep.strength = round(min(2.5, ep.strength + 0.35), 3)
        after = sum(self.retention(e, next_day) for e in chosen) / len(chosen)
        return {
            "replayed": len(chosen),
            "before_retention": round(before, 4),
            "after_retention": round(after, 4),
            "gain": round(after - before, 4),
            "scenes": [e.text for e in chosen],
        }

    def forgetting_curve(self, days=(1, 3, 7, 14), now: float | None = None) -> dict:
        """Measure average retention over future days for replayed vs unreplayed episodes."""
        now = clock() if now is None else now
        replayed = [e for e in self.episodes if e.replays > 0]
        unreplayed = [e for e in self.episodes if e.replays == 0]
        curve = {}
        for d in days:
            t = now + d * 86400.0
            curve[f"day_{d}"] = {
                "replayed": round(sum(self.retention(e, t) for e in replayed) / len(replayed), 4) if replayed else 0.0,
                "unreplayed": round(sum(self.retention(e, t) for e in unreplayed) / len(unreplayed), 4) if unreplayed else 0.0,
            }
        return curve

    def consolidate(self, threshold: int = 3) -> dict[str, float]:
        """Estimate theme frequency across distinct episodes."""
        counts = Counter(w for e in self.episodes for w in words(e.text) if len(w) > 3)
        self.beliefs = {w: n / len(self.episodes) for w, n in sorted(counts.items())
                        if n >= threshold}
        return self.beliefs
