"""A scheduled ferry route and consistent geography for Reedwick and beyond."""
from collections import deque
from dataclasses import dataclass, field

STOPS = ("landing", "reed workshop", "school", "allotment", "post house")
TASKS = {
    "craft": ("reed workshop", "basket", "I wove a reed basket with Nell."),
    "teaching": ("school", "lesson", "I showed Teo how to weave the first row."),
    "garden": ("allotment", "seedlings", "I planted beans in the village garden."),
    "writing": ("post house", "letter", "I wrote home about the bean shoots."),
}

# Consistent undirected geography of Reedwick and its outskirts.
REEDWICK_MAP = {
    "landing": ("reed workshop", "post house", "stone quay"),
    "reed workshop": ("landing", "school", "allotment"),
    "school": ("reed workshop", "post house"),
    "allotment": ("reed workshop", "mill road"),
    "post house": ("landing", "school", "mill road"),
    "stone quay": ("landing", "river bluff"),
    "mill road": ("allotment", "post house", "river bluff"),
    "river bluff": ("stone quay", "mill road"),
}

REEDWICK_PEOPLE = {
    "Nell": {"place": "reed workshop", "role": "weaver", "greeting": "Nell showed me how damp reeds bend without snapping."},
    "Teo": {"place": "school", "role": "apprentice", "greeting": "Teo counted every woven row with care."},
    "Bram": {"place": "landing", "role": "ferryman", "greeting": "Bram read the river current before casting off."},
    "Ona": {"place": "post house", "role": "postmistress", "greeting": "Ona tied the village letters in waxed twine."},
    "Kael": {"place": "mill road", "role": "miller", "greeting": "Kael brushed flour from his sleeves and pointed out the ridge."},
}


def find_reedwick_route(start: str, end: str) -> list[str]:
    """Shortest consistent path between two Reedwick places."""
    if start not in REEDWICK_MAP or end not in REEDWICK_MAP:
        return []
    queue = deque([[start]])
    seen = {start}
    while queue:
        path = queue.popleft()
        here = path[-1]
        if here == end:
            return path
        for nxt in REEDWICK_MAP[here]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(path + [nxt])
    return []


@dataclass
class Journey:
    location: str = "home"
    elapsed: int = 0
    itinerary: list = field(default_factory=list)
    milestones: dict = field(default_factory=dict)
    visits: list = field(default_factory=list)
    goods: list = field(default_factory=list)
    preparations: list = field(default_factory=list)
    known_routes: dict = field(default_factory=dict)
    people_met: list = field(default_factory=list)
    recoveries: list = field(default_factory=list)
    changes_brought_home: list = field(default_factory=list)
    off_route: bool = False

    def view(self):
        return dict(location=self.location, goods=self.goods.copy(),
                    next=self.itinerary[0] if self.itinerary else None)

    def prepare(self, stage: int, energy: int, bag: list, weather: str = "clear") -> dict:
        """Prepare supplies and readiness before boarding the Reedwick ferry."""
        supplies = []
        if energy >= 12:
            supplies.append("rested")
        if bag:
            supplies.extend(item.split("#")[0] for item in bag[:3])
        if weather == "rain":
            supplies.append("rain cloak")
        else:
            supplies.append("travel satchel")
        ready = stage >= 3 and energy >= 8
        plan = {
            "ready": ready,
            "stage": stage,
            "energy": energy,
            "weather": weather,
            "supplies": supplies,
            "note": "Packed and ready for the Reedwick ferry." if ready else "Need more rest or maturity before sailing.",
        }
        self.preparations.append(plan)
        return plan

    def learn_route(self, origin: str, destination: str) -> list[str]:
        """Learn and store a consistent route in Reedwick."""
        path = find_reedwick_route(origin, destination)
        if path:
            self.known_routes[f"{origin}->{destination}"] = path
        return path

    def wander_off_route(self, spot: str = "river bluff") -> dict:
        """Stray onto an outskirts path and notice being lost."""
        if spot not in REEDWICK_MAP:
            spot = "river bluff"
        self.location = "Reedwick " + spot
        self.off_route = True
        return {
            "lost": True,
            "location": self.location,
            "observation": f"The lanes look unfamiliar near the {spot}; I hear the river to the west.",
        }

    def recover_route(self, target: str = "landing") -> dict:
        """Recover orientation using river landmarks and consistent Reedwick roads."""
        current = self.location.replace("Reedwick ", "") if self.location.startswith("Reedwick ") else "river bluff"
        if current not in REEDWICK_MAP:
            current = "river bluff"
        path = find_reedwick_route(current, target)
        if path:
            self.known_routes[f"{current}->{target}"] = path
            self.location = "Reedwick " + target
            self.off_route = False
            rec = {
                "from": current,
                "to": target,
                "path": path,
                "steps": len(path) - 1,
                "recovered": True,
                "note": f"Followed the river sound from {current} back to {target} via {' -> '.join(path)}.",
            }
            self.recoveries.append(rec)
            return rec
        return {"from": current, "to": target, "path": [], "steps": 0, "recovered": False, "note": "Still searching."}

    def start(self, stage, market, day):
        if stage != 3 or not market or self.itinerary or self.visits:
            return False
        self.prepare(stage=stage, energy=16, bag=self.goods, weather="clear")
        self.itinerary = ["outbound"]*16 + ["landing"]
        for task, (stop, _, _) in TASKS.items():
            self.itinerary.extend([stop, task, "rest"])
        self.itinerary.extend(["landing", "rest", "rest"] + ["homebound"]*16)
        self.visits.append(dict(depart=day))
        return True

    def step(self, life):
        if not life.body.energy:
            life.body.act("rest", life.world)
            return "rest", True
        action = self.itinerary.pop(0)
        day = life.lived_hours//24+1
        visit = self.visits[-1]
        if action in ("outbound", "homebound"):
            self.location = "river"
            self.elapsed += 1
            if self.elapsed == 16:
                self.elapsed = 0
                if action == "outbound":
                    self.location = "Reedwick landing"
                    visit["arrive"] = day
                    if "Bram" not in self.people_met:
                        self.people_met.append("Bram")
                else:
                    self.location = "home"
                    visit["return"] = day
                    change = (
                        f"I returned from Reedwick changed: I learned {', '.join(sorted(self.milestones))} "
                        f"and met {', '.join(self.people_met)}."
                    )
                    if change not in self.changes_brought_home:
                        self.changes_brought_home.append(change)
            line = ("I sailed toward " if self.elapsed else "I arrived at ") + ("Reedwick." if action == "outbound" else "the market.")
        elif action in STOPS:
            prev = self.location.replace("Reedwick ", "") if self.location.startswith("Reedwick ") else "landing"
            if prev in REEDWICK_MAP and action in REEDWICK_MAP:
                self.learn_route(prev, action)
            self.location = "Reedwick "+action
            for person, info in REEDWICK_PEOPLE.items():
                if info["place"] == action and person not in self.people_met:
                    self.people_met.append(person)
            line = "I walked to "+self.location+"."
            life.body.energy -= 1
        elif action == "rest":
            life.body.act("rest", life.world)
            line = "I rested by the reeds."
        else:
            stop, product, line = TASKS[action]
            if self.location != "Reedwick "+stop or life.learning.get("stage") != 3:
                return "wait", False
            if action == "teaching" and "basket" not in self.goods:
                return "wait", False
            self.goods.append(product)
            self.milestones[action] = dict(day=day, place=self.location, result=line)
            life.body.energy -= 1
        life.mind.experience(line, .15, [])
        return action, True


def reedwick_eval() -> dict:
    """Verify Reedwick geography consistency, preparation, route learning, lost-and-recover, and homecoming."""
    from .village import leaks

    # Check undirected symmetry of REEDWICK_MAP
    symmetric = all(
        a in REEDWICK_MAP.get(b, ())
        for a, neighbours in REEDWICK_MAP.items()
        for b in neighbours
    )
    j = Journey()
    prep = j.prepare(stage=3, energy=16, bag=["book", "apple"], weather="clear")
    route = j.learn_route("landing", "allotment")
    lost = j.wander_off_route("river bluff")
    rec = j.recover_route("landing")

    all_text = " ".join([
        prep["note"],
        lost["observation"],
        rec["note"],
        *(info["greeting"] for info in REEDWICK_PEOPLE.values()),
    ])
    return {
        "geography_symmetric": symmetric,
        "places_count": len(REEDWICK_MAP),
        "residents_count": len(REEDWICK_PEOPLE),
        "prepared": prep["ready"],
        "route_learned_steps": max(0, len(route) - 1),
        "lost_and_recovered": bool(lost["lost"] and rec["recovered"] and not j.off_route),
        "recovery_steps": rec["steps"],
        "leak_hits": len(leaks(all_text)),
    }
