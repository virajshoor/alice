"""Coordinate the organs independently of speech."""
from dataclasses import dataclass, field
from time import time
from .affect import Affect, clamp
from .drives import Drives
from .memory import Episode, Memory
from .self_model import SelfModel


@dataclass
class Mind:
    """All durable state, including the conversation boundary."""
    affect: Affect = field(default_factory=Affect)
    memory: Memory = field(default_factory=Memory)
    drives: Drives = field(default_factory=Drives)
    self_model: SelfModel = field(default_factory=SelfModel)
    ended: bool = False

    def tick(self, now: float) -> None:
        """Advance both clocks."""
        self.affect.tick(now)
        self.drives.tick(now)

    def experience(self, text: str, p: float, people: list[str]) -> None:
        """Store event polarity separately from accumulated affect."""
        now = time()
        self.tick(now)
        p = clamp(p)
        self.affect.appraise(p, .6)
        self.memory.episodes.append(Episode(text, p, people.copy(), now))
        for person in people:
            self.self_model.warm(person, p*.2)
        if p > .3:
            self.drives.attachment.satisfy(.15)
            self.drives.curiosity.satisfy(.1)

    def damage_signal(self, reason: str) -> None:
        """Record a diagnostic signal without attributing blame."""
        self.experience("damage: " + reason, -.8, [])

    def reflect(self) -> str:
        """Consolidate and summarize observable state."""
        self.memory.consolidate()
        return (f"{self.self_model.describe()} My affect is {self.affect.label()}, "
                f"mood {self.affect.mood:+.2f}. My strongest drive is "
                f"{self.drives.strongest()}. I have {len(self.memory.episodes)} episodes.")
