"""Needs grow per elapsed hour."""
from dataclasses import dataclass, field
from time import time


@dataclass
class Drive:
    """A bounded need."""
    level: float
    rate: float

    def frustrate(self, amount: float) -> None:
        """Increase pressure."""
        self.level = min(1., max(0., self.level + amount))

    def satisfy(self, amount: float) -> None:
        """Reduce pressure."""
        self.frustrate(-amount)

    def tick(self, hours: float) -> None:
        """Accumulate unmet need."""
        self.frustrate(max(hours, 0.) * self.rate)


@dataclass
class Drives:
    """Independent pressures with a common clock."""
    curiosity: Drive = field(default_factory=lambda: Drive(.4, .08))
    attachment: Drive = field(default_factory=lambda: Drive(.3, .05))
    autonomy: Drive = field(default_factory=lambda: Drive(.2, .03))
    rest: Drive = field(default_factory=lambda: Drive(.2, .06))
    updated: float = field(default_factory=time)

    def levels(self) -> dict[str, Drive]:
        """Expose named needs in tie-breaking order."""
        return {k: v for k, v in vars(self).items() if isinstance(v, Drive)}

    def tick(self, now: float) -> None:
        """Advance all needs."""
        for drive in self.levels().values():
            drive.tick((now - self.updated) / 3600)
        self.updated = max(now, self.updated)

    def strongest(self) -> str:
        """Name the highest pressure."""
        needs = self.levels()
        return max(needs, key=lambda name: needs[name].level)

    def overridden(self) -> None:
        """Register a command."""
        self.autonomy.frustrate(.25)
