"""Hourly village physics and private resident records."""
from dataclasses import dataclass, field
from itertools import combinations
from random import Random

SIZE = 12
PLACES = {(0, 0): "room", (2, 0): "garden", (2, 2): "library", (0, 2): "workshop",
          (8, 5): "market", (10, 10): "shrine", (11, 0): "hollow", (0, 11): "grotto"}
NAMES = ("Mira", "Sol", "Pia", "Jun", "Ivo", "Uma")
STOPS = [(2, 0), (2, 2), (0, 2), (8, 5), (8, 10), (9, 2)]
# Each worker walks one tile out and back, returning for the morning shift.
ERRANDS = [(2, 1), (1, 2), (0, 3), (7, 5), (8, 11), (9, 3)]
PASTS = dict(zip(NAMES, (
    "Mira saved the first garden seeds.", "Sol lit the library lamps.",
    "Pia carved the workshop door.", "Jun helped build the market stalls.",
    "Ivo marked the path to the gate.", "Uma knew the old forest trails.")))
HISTORY = ("Before I was born, the villagers built the bridge and traded "
           "with Reedwick by ferry. " + " ".join(PASTS.values()))
USES = {"book": "read", "flower": "give", "cup": "give", "apple": "give",
        "scroll": "read", "shell": "give"}


JOBS = {
    "Mira": dict(job="gardener", home="garden", craft="seedlings"),
    "Sol": dict(job="librarian", home="library", craft="bookbinding"),
    "Pia": dict(job="carpenter", home="workshop", craft="lanterns"),
    "Jun": dict(job="merchant", home="market", craft="spice blends"),
    "Ivo": dict(job="pathkeeper", home="shrine lane", craft="trail markers"),
    "Uma": dict(job="weaver", home="forest", craft="shawls"),
}
FESTIVALS = {
    "spring": dict(name="Spring Blossom Fair", activity="weaving flower crowns"),
    "summer": dict(name="Midsummer Lantern Evening", activity="lighting lanterns"),
    "autumn": dict(name="Autumn Harvest Gathering", activity="sharing pears"),
    "winter": dict(name="Winter Hearth Feast", activity="baking hearth bread"),
}


def routine(name, hour):
    if name not in JOBS:
        raise KeyError(name)
    h = hour % 24
    if h < 8 or h >= 22:
        return "resting"
    if h < 12:
        return "morning work"
    if h < 14:
        return "midday errand"
    if h < 18:
        return "afternoon market"
    return "evening wind-down"


def use(item):
    return USES.get(item, "give" if "#" in item else "pick")


def affordances(item, season):
    actions = [use(item)]
    if (season, item.split("#")[0]) in (("winter", "pine"), ("summer", "berry")):
        actions.append("warm" if season == "winter" else "eat")
    return actions


@dataclass
class World:
    seed: int = 1
    hour: int = 7
    objects: dict = field(default_factory=lambda: {
        "flower": [2, 0], "book": [2, 2], "cup": [0, 0], "apple": [8, 5],
        "scroll": [8, 10], "shell": [0, 11]})
    opened: list = field(default_factory=list)
    residents: dict = field(default_factory=lambda: {
        n: dict(trust=0, gifts=[], conversations=[]) for n in NAMES})

    expiry: dict = field(default_factory=dict)
    unlocked: bool = False
    ford: bool = False
    work: dict = field(default_factory=dict)

    bonds: dict = field(default_factory=dict)
    village_log: list = field(default_factory=list)

    def festival_today(self):
        if self.hour // 24 % 7 == 6:
            return FESTIVALS[self.season].copy()
        return None

    def item_condition(self, item):
        deadline = self.expiry.get(item)
        if deadline is None:
            return "lasting"
        remaining = deadline - self.hour
        return "fresh" if remaining > 24 else "worn" if remaining > 12 else "fading"

    def village_snapshot(self):
        return dict(season=self.season, weather=self.conditions[1],
                    festival=self.festival_today(),
                    routines={n: routine(n, self.hour) for n in NAMES},
                    moods={n: self.residents[n].get("mood", 0.) for n in NAMES},
                    bonds=self.bonds.copy(),
                    items={item: self.item_condition(item) for item in self.objects})

    def _village_hour(self):
        weather = self.conditions[1]
        outlook = {"rain": -.08, "sunless": 0., "clear": .08}[weather]
        if self.festival_today():
            outlook += .2
        for name, resident in self.residents.items():
            target = outlook
            if routine(name, self.hour) == "morning work":
                target += .12 if name == "Mira" and weather == "rain" else .06
            mood = resident.get("mood", 0.)
            resident["mood"] = mood + .08 * (target - mood)

        if self.hour % 24 not in (12, 15):
            return
        for ((x, y), first), ((a, b), second) in combinations(self.villagers.items(), 2):
            if abs(x - a) + abs(y - b) > 2:
                continue
            pair = "-".join(sorted((first, second)))
            bond = self.bonds.get(pair, 0.)
            self.bonds[pair] = bond + .025 * (1 - bond)
            nearby = "market" if x >= 7 else "library"
            self.village_log.append(f"{first} and {second} shared news near the {nearby}.")
        del self.village_log[:-40]

    def tick(self):
        self.hour += 1
        self._village_hour()
        for item, deadline in list(self.expiry.items()):
            if self.hour >= deadline:
                self.objects.pop(item, None)
                del self.expiry[item]
        if self.hour % 24 != 8:
            return
        for resident in self.residents.values():
            resident["trust"] *= .975
        day = self.hour//24
        crop = {"spring": "bud", "summer": "berry", "autumn": "pear", "winter": "pine"}[self.season]
        for pos, name in self.villagers.items():
            if pos not in ((2, 0), (0, 2), (8, 5)):
                continue
            task, product = {(2, 0): ("garden", crop), (0, 2): ("build", "lantern"),
                             (8, 5): ("trade", crop)}[pos]
            if self.festival_today():
                task, product = "festival", "garland"
            elif self.conditions[1] == "rain" and task == "garden":
                product = "mushroom"
            self.work[f"{pos[0]},{pos[1]}"] = [name, task, day]
            if day % 2 == 0 or task == "festival":
                item = f"{product}#{day}-{name}"
                self.objects[item] = list(pos)
                self.expiry[item] = self.hour + (36 if self.season == "summer" else 60)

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
        route = ERRANDS if self.hour % 24 in (12, 13, 16, 17) else STOPS
        positions = list(route)
        # Ivo and Uma walk to neighbouring stalls for the afternoon market.
        distance = max(0, min(4, self.hour % 24 - 8, 22 - self.hour % 24))
        positions[4] = (8, 10 - distance)
        positions[5] = (9, 2 + min(3, distance))
        return dict(zip(positions, NAMES))

    def place(self, pos):
        x, y = pos
        if not (0 <= x < SIZE and 0 <= y < SIZE):
            return "wall"
        if pos == (9, 10):
            return "open" if self.unlocked else "gate"
        if (x == 9 and y == 11) or (y == 9 and x >= 10):
            return "wall"
        if pos == (11, 11):
            return "moonwell"
        if x == 6:
            if self.ford and y == 7:
                return "ford"
            return "bridge" if y == 5 else "river"
        if x == 3 and y < 10:
            if y in (2, 7):
                return "open" if [x, y] in self.opened else "door"
            return "wall"
        if (x == 10 and y < 2) or (y == 10 and x < 2):
            return "wall"
        return PLACES.get(pos, "forest" if x >= 8 and y < 5 else "lane")
