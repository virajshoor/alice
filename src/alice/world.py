"""A clock and reproducible local conditions. One tick is one hour."""
from dataclasses import dataclass, field
from random import Random

PLACES = {(0, 0): "room", (2, 0): "garden", (2, 2): "library", (0, 2): "workshop"}


@dataclass
class World:
    seed: int = 1
    hour: int = 7
    objects: dict = field(default_factory=lambda: {"flower": [2, 0], "book": [2, 2], "cup": [0, 0]})

    @property
    def conditions(self):
        rng = Random(self.seed * 1000003 + self.hour)
        return ("day" if 6 <= self.hour % 24 < 19 else "night",
                rng.choice(["sunless", "clear", "rain"]),
                rng.choice(["bell", "birds", "wind"]))

    @property
    def villagers(self):
        shift = self.hour // 4
        return {list(PLACES)[(shift+i) % 4]: name
                for i, name in enumerate(["Mira", "Sol"])}

    def place(self, pos):
        return PLACES.get(pos, "lane")
