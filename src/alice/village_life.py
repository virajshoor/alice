"""Persistent village history independent of the world's tiles and inventory."""
from copy import deepcopy

from .village import leaks


CROPS = {"spring": "peas", "summer": "beans", "autumn": "squash", "winter": "kale"}
STAGES = {0: "planted", 6: "sprouting", 13: "flowering", 20: "harvested"}
STORIES = {
    "Mira": ("found a wild pear", "saved its seeds", "raised a pear sapling", "gave the orchard its first tree"),
    "Sol": ("sketched a sundial", "cut a slate circle", "marked the noon shadow", "unveiled the square's sundial"),
    "Pia": ("gathered madder roots", "dyed wool red", "wove a scarlet sail", "hoisted the sail at the quay"),
    "Jun": ("heard a lost lamb", "brought the lamb home", "built a hillside pen", "led the flock uphill"),
    "Ivo": ("found a split bell", "melted down the bronze", "cast a smaller bell", "rang the new bell at dusk"),
    "Uma": ("collected old lullabies", "wrote down the verses", "gathered a choir", "led a lantern concert"),
}
TRADITIONS = {
    "Mira": "shared pear cuttings",
    "Sol": "checked the sundial at noon",
    "Pia": "stitched a sail for the ferry",
    "Jun": "led the lambs to pasture",
    "Ivo": "rang the bronze bell",
    "Uma": "gathered the singers",
}
VISITORS = (
    ("Fern", "Reedwick", "clay glazes", "a blue cup", "a kiln that survived a flood"),
    ("Bram", "Hill End", "fiddle tunes", "a bow", "a dance that lasted till dawn"),
    ("Lark", "Reedwick", "loom patterns", "a sash", "the tapestry in the ferry house"),
    ("Owen", "Salt Bay", "oak keels", "an oar", "a crossing through thick fog"),
    ("Tamsin", "West Fen", "marsh herbs", "mint", "the hidden spring under the reeds"),
)


class VillageChronicle:
    def __init__(self, seed=0):
        self.seed = seed
        self.day = self.rain_days = self.repair_progress = 0
        self.bridge = "intact"
        self.plots = []
        self.arcs = dict.fromkeys(STORIES, 0)
        self.visits = []
        self.artefacts = []
        self.history = {}
        self.unique_events_seen = set()

    def place_artefact(self, name, place, note, day):
        if any(leaks(value) for value in (name, place, note)):
            raise ValueError("Please use village words.")
        self.artefacts.append(dict(name=name, place=place, note=note, day=day,
                                   notices=[], moves=[], last_interaction=day))

    def inspect_place(self, place, day):
        lines = []
        for item in self.artefacts:
            if day < item["day"]:
                continue
            location = item["place"]
            for move in item["moves"]:
                if move["day"] > day:
                    break
                if place in (move["origin"], move["destination"]):
                    lines.append(move["line"])
                location = move["destination"]
            if location == place:
                lines.append(f'{item["name"]} at {place}: {item["note"]}')
                lines.extend(n["line"] for n in item["notices"] if n["day"] <= day)
        return lines

    def resident_interact(self, day):
        events = []
        for i, item in enumerate(self.artefacts):
            age = day - item["day"]
            if day <= item["last_interaction"] or (age != 1 and age % 7):
                continue
            who = tuple(STORIES)[(day + i + self.seed) % len(STORIES)]
            name = item["name"]
            if age % 21 == 0:
                origin = item["moves"][-1]["destination"] if item["moves"] else item["place"]
                destination = "the mill" if origin == "the square" else "the square"
                line = f"{who} moved {name} from {origin} to {destination}."
                item["moves"].append(dict(day=day, who=who, origin=origin,
                                          destination=destination, line=line))
            else:
                line = f'{who} noticed {name} and read aloud, “{item["note"]}”'
                item["notices"].append(dict(day=day, who=who, line=line))
            item["last_interaction"] = day
            events.append(line)
        return events

    def _bridge_events(self, weather):
        self.rain_days = self.rain_days + 1 if weather == "rain" else 0
        if self.bridge == "intact" and (weather == "storm" or self.rain_days >= 2):
            self.bridge = "damaged"
            return ["Floodwater tore planks from the river bridge."]
        if self.bridge in ("damaged", "repairing") and weather != "storm":
            who = tuple(STORIES)[self.repair_progress]
            self.repair_progress += 1
            self.bridge = "repairing"
            events = [f"{who} fitted plank {self.repair_progress} on the river bridge."]
            if self.repair_progress == len(STORIES):
                self.bridge = "rebuilt"
                events.append("The rebuilt bridge opened to carts again.")
            return events
        return []

    def advance_day(self, day, season, weather):
        """Call once per village day. Replaying an earlier day has no effect."""
        if day <= self.day:
            return []
        species = CROPS[season]
        events = self._bridge_events(weather)
        if not self.plots or self.plots[-1]["stage"] == "harvested":
            self.plots.append(dict(day=day, species=species, stage=None))
        plot = self.plots[-1]
        stage = STAGES[max(age for age in STAGES if age <= day - plot["day"])]
        if stage != plot["stage"]:
            plot["stage"] = stage
            events.append(f'The {plot["species"]} in the river plot are {stage}.')

        for i, (who, story) in enumerate(STORIES.items()):
            step = self.arcs[who]
            if step < len(story) and day >= 1 + 2*i + 26*step:
                events.append(f"{who} {story[step]}.")
                self.arcs[who] += 1
            elif step == len(story) and (day - 1 - 2*i) % 26 == 0:
                events.append(f"{who} {TRADITIONS[who]} for the {season} gathering.")

        if (day - 1) % 8 == 0:
            who, home, topic, trade, tale = VISITORS[((day-1)//8 + self.seed) % len(VISITORS)]
            if (day - 1) // (8 * len(VISITORS)) % 2:
                topic, tale = tale, f"learning about {topic} in {home}"
            self.visits.append(dict(day=day, name=who, home=home, topic=topic,
                                    trade=trade, story=tale))
            events.append(f"{who} arrived from {home} to talk about {topic}, "
                          f"trade {trade} for {species} and tell of {tale}.")
        events.extend(self.resident_interact(day))
        self.day = day
        self.history[str(day)] = events.copy()
        self.unique_events_seen.update(events)
        return events

    def to_dict(self):
        return deepcopy({**vars(self), "unique_events_seen": sorted(self.unique_events_seen)})

    @classmethod
    def from_dict(cls, data):
        ledger = cls(data["seed"])
        vars(ledger).update(deepcopy(data))
        ledger.unique_events_seen = set(ledger.unique_events_seen)
        return ledger


def novelty_eval(days=90):
    ledger = VillageChronicle()
    ledger.place_artefact("Willow basket", "the quay", "For the berry pickers.", 1)
    early = late = total = hits = 0
    for day in range(1, days + 1):
        before = len(ledger.unique_events_seen)
        season = tuple(CROPS)[((day - 1) // 21) % 4]
        weather = ("clear", "sunless", "rain", "rain", "clear")[(day - 1) % 5]
        events = ledger.advance_day(day, season, weather)
        total += len(events)
        hits += sum(len(leaks(line)) for line in events)
        novel = len(ledger.unique_events_seen) - before
        if day <= 40:
            early += novel
        elif 50 <= day <= 90:
            late += novel
    return dict(days=days, total_events=total, early_novel_1_40=early,
                late_novel_50_90=late, bridge_repaired=ledger.bridge == "rebuilt",
                crops_harvested=sum(p["stage"] == "harvested" for p in ledger.plots),
                visitors_met=len({v["name"] for v in ledger.visits}),
                artefacts_noticed=sum(bool(a["notices"]) for a in ledger.artefacts),
                villager_arcs_completed=sum(n == len(STORIES[w]) for w, n in ledger.arcs.items()),
                leak_hits=hits)
