"""A small scheduled ferry route outside the home observation grid."""
from dataclasses import dataclass, field

STOPS = ("landing", "reed workshop", "school", "allotment", "post house")
TASKS = {
    "craft": ("reed workshop", "basket", "I wove a reed basket with Nell."),
    "teaching": ("school", "lesson", "I showed Teo how to weave the first row."),
    "garden": ("allotment", "seedlings", "I planted beans in the village garden."),
    "writing": ("post house", "letter", "I wrote home about the bean shoots."),
}


@dataclass
class Journey:
    location: str = "home"
    elapsed: int = 0
    itinerary: list = field(default_factory=list)
    milestones: dict = field(default_factory=dict)
    visits: list = field(default_factory=list)
    goods: list = field(default_factory=list)

    def view(self):
        return dict(location=self.location, goods=self.goods.copy(),
                    next=self.itinerary[0] if self.itinerary else None)

    def start(self, stage, market, day):
        if stage != 3 or not market or self.itinerary or self.visits:
            return False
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
                else:
                    self.location = "home"
                    visit["return"] = day
            line = ("I sailed toward " if self.elapsed else "I arrived at ") + ("Reedwick." if action == "outbound" else "the market.")
        elif action in STOPS:
            self.location = "Reedwick "+action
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
