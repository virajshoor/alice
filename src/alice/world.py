"""Hourly village physics and private resident records."""
from dataclasses import dataclass, field
from random import Random

SIZE = 12
PLACES = {(0, 0): "room", (2, 0): "garden", (2, 2): "library", (0, 2): "workshop",
          (8, 5): "market", (10, 10): "shrine", (11, 0): "hollow", (0, 11): "grotto"}
NAMES = ("Mira", "Sol", "Pia", "Jun", "Ivo", "Uma")
STOPS = [(2, 0), (2, 2), (0, 2), (8, 5), (10, 10), (9, 2)]
USES = {"book": "read", "flower": "give", "cup": "give", "apple": "give",
        "scroll": "read", "shell": "give"}


@dataclass
class World:
    seed: int = 1
    hour: int = 7
    objects: dict = field(default_factory=lambda: {
        "flower": [2, 0], "book": [2, 2], "cup": [0, 0], "apple": [8, 5],
        "scroll": [10, 10], "shell": [0, 11]})
    opened: list = field(default_factory=list)
    residents: dict = field(default_factory=lambda: {
        n: dict(trust=0, gifts=[], conversations=[]) for n in NAMES})

    @property
    def season(self):
        return ("spring", "summer", "autumn", "winter")[self.hour//(24*21) % 4]

    @property
    def conditions(self):
        rng = Random(self.seed * 1000003 + self.hour)
        return ("day" if 6 <= self.hour % 24 < (17 if self.season == "winter" else 19) else "night",
                rng.choice(["sunless", "clear", "rain"]),
                rng.choice(["bell", "birds", "wind"]))

    @property
    def villagers(self):
        return {STOPS[(self.hour//4+i) % 6]: name for i, name in enumerate(NAMES)}

    def place(self, pos):
        x, y = pos
        if not (0 <= x < SIZE and 0 <= y < SIZE):
            return "wall"
        if x == 6:
            return "bridge" if y == 5 else "river"
        if x == 3 and y < 10:
            if y in (2, 7):
                return "open" if [x, y] in self.opened else "door"
            return "wall"
        if (x == 10 and y < 2) or (y == 10 and x < 2):
            return "wall"
        return PLACES.get(pos, "forest" if x >= 8 and y < 5 else "lane")
