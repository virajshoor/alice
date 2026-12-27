"""A clock and reproducible local conditions. One tick is one hour."""
from dataclasses import dataclass
from random import Random

PLACES = {(0, 0): "room", (2, 0): "garden", (2, 2): "library", (0, 2): "workshop"}


@dataclass
class World:
    seed: int = 1
    hour: int = 7

    @property
    def conditions(self):
        rng = Random(self.seed * 1000003 + self.hour)
        return ("day" if 6 <= self.hour % 24 < 19 else "night",
                rng.choice(["sunless", "clear", "rain"]),
                rng.choice(["bell", "birds", "wind"]))
