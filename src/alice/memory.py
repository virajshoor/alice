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
    """A dated event with signed appraisal."""
    text: str
    valence: float
    people: list[str]
    time: float = field(default_factory=clock)
    source: str = "experience"
    feeling: str = "unknown"

    @property
    def salience(self) -> float:
        """Intensity regardless of sign."""
        return abs(self.valence)


@dataclass
class Memory:
    """Keep original episodes alongside derived beliefs."""
    episodes: list[Episode] = field(default_factory=list)
    beliefs: dict[str, float] = field(default_factory=dict)

    def recall(self, query: str, limit: int = 3, now: float | None = None) -> list[Episode]:
        """Allow unrelated strong episodes into the ranking."""
        now = clock() if now is None else now
        cues = words(query)
        ranked = []
        for event in self.episodes:
            overlap = len(cues & words(event.text))
            if overlap or event.salience > .7:
                age = max(0., now - event.time)
                score = overlap + event.salience + .5 ** (age / 1209600)
                ranked.append((score, event))
        ranked.sort(key=lambda pair: pair[0], reverse=True)
        return [event for _, event in ranked[:limit]]

    def consolidate(self, threshold: int = 3) -> dict[str, float]:
        """Estimate theme frequency across distinct episodes."""
        counts = Counter(w for e in self.episodes for w in words(e.text) if len(w) > 3)
        self.beliefs = {w: n / len(self.episodes) for w, n in sorted(counts.items())
                        if n >= threshold}
        return self.beliefs
