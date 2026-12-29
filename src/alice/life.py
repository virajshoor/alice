"""Simulation boundary. Only observations and action feedback enter the mind."""
from dataclasses import dataclass, field, asdict
from pathlib import Path
from .body import Body, DIRECTIONS
from .world import World, SIZE, use
from collections import deque
from .senses import observe
from .mind import Mind
from .journey import Journey
from .journal import reflect_week, weigh
from .reasoning import effects, explain_action, plan, listen, witness
from .manners import choose, exchange
from .persistence import restore, checkpoint, resume
from .cognition import WorldPredictor, SocialPredictor, EpistemicCuriosity
from .village_life import VillageChronicle


@dataclass
class Life:
    world: World = field(default_factory=World)
    body: Body = field(default_factory=Body)
    mind: Mind = field(default_factory=Mind)
    learning: dict = field(default_factory=dict)

    projects: list = field(default_factory=list)
    lived_hours: int = 0
    journey: Journey = field(default_factory=Journey)
    cognition_state: dict = field(default_factory=dict)
    chronicle_state: dict = field(default_factory=dict)

    def __post_init__(self):
        m = self.mind
        if m.clock is None:
            if m.memory.episodes or m.ended:
                m.clock = max(m.affect.updated, m.drives.updated)
            else:
                m.clock = m.affect.updated = m.drives.updated = self.world.hour*3600
        if not self.cognition_state:
            self.cognition_state = dict(
                world=WorldPredictor().to_dict(),
                social=SocialPredictor().to_dict(),
            )
        if not self.chronicle_state:
            self.chronicle_state = VillageChronicle(seed=0).to_dict()

    def world_predictor(self):
        return WorldPredictor.from_dict(self.cognition_state.get("world", {}))

    def social_predictor(self):
        return SocialPredictor.from_dict(self.cognition_state.get("social", {}))

    def chronicle(self):
        data = self.chronicle_state
        return VillageChronicle.from_dict(data) if data else VillageChronicle(seed=0)

    def place_artefact(self, name, place, note):
        ledger = self.chronicle()
        day = max(1, self.lived_hours // 24 + 1)
        ledger.place_artefact(name, place, note, day)
        self.chronicle_state = ledger.to_dict()
        return ledger.inspect_place(place, day)

    def curiosity_goal(self, candidates):
        return EpistemicCuriosity().choose_goal(
            self.world_predictor(), self.social_predictor(), candidates
        )

    def look(self):
        if self.journey.itinerary:
            return self.journey.view()
        view = observe(self.body, self.world)
        self.mind.perceive(view)
        for key, tile in view["seen"].items():
            if key not in self.mind.route and tile["place"] not in ("wall", "river"):
                self.record("explore", key, "locate")
            for item in tile["items"]:
                self.record("fetch", item, "locate "+key)
            if tile["person"]:
                self.record("befriend", tile["person"], "see")
        return view

    def step(self, action=None, *, multisensory=False):
        if action is not None and action not in (
                "walk", "turn", "rest", "pick", "open", "unlock", "eat", "warm",
                "read", "talk", "give"):
            raise ValueError("Unknown village action")
        m, b = self.mind, self.body
        stage = self.learning.get("stage", 0)
        if (action is None and not self.journey.itinerary and self.lived_hours % 24 == 0
                and b.energy == 16):
            self.journey.start(stage, self.world.place((b.x, b.y)) == "market",
                               self.lived_hours//24+1)
        if self.journey.itinerary:
            result = self.journey.step(self) if action is None else ("wait", False)
            m.away = self.journey.location if self.journey.itinerary else ""
            self.advance(1)
            return result
        previous = len(m.landmarks) + len(m.discoveries)
        view = self.look()
        m.choose()
        goal = m.goals[-1]["action"]
        here = f"{b.x},{b.y}"
        tile = view["seen"][here]
        person = tile["person"]
        stage = self.learning.get("stage", 0)
        intent = plan(m, view, self.projects)
        if action is None:
            action = decide(view, m, goal, self.projects, stage, intent,
                            stage == 3 and not self.journey.visits)
        if action in ("turn", "walk"):
            dx, dy = DIRECTIONS[b.facing]
            ahead = f"{b.x+dx},{b.y+dy}"
            if action == "walk" and ahead not in m.route:
                self.record("explore", ahead, "face from "+here)
                if ahead in view["seen"] and view["seen"][ahead]["place"] not in (
                        "wall", "gate", "door", "river"):
                    self.record("explore", ahead, "verify passage")
        manner = None
        if action == "talk" and person and b.energy:
            context, manner = choose(m, person, tile["place"])
            line, reply = exchange(m, self.world.residents[person], person, context, manner)
            if manner == "decline":
                action = "rest"
        ok = b.act(action, self.world, stage)
        if ok and action == "talk":
            b.feedback = f"{reply} I said {line} " + b.feedback
            if m.strict:
                b.feedback += " Caregiver: " + m.exchanges[-1]["guidance"]
        if ok and action == "pick" and person:
            witness(m.models, person, b.bag[-1], "Alice")
        if ok and action == "give":
            item = next(k for k in view["body"]["bag"] if k not in b.bag)
            witness(m.models, person, item, person)
            delivery = m.plans.get(item)
            if delivery:
                if delivery.get("recipient") != person:
                    delivery["replans"] += 1
                    delivery.update(recipient=person, stop=here)
                delivery["steps"].extend(["meet "+person, "give", b.feedback])
                delivery["done"] = True
        actual = effects(action, ok, view["body"], b.sense())
        predicted = explain_action(action, ok)
        m.causes.append(dict(time=m.clock, action=action, effect=actual,
                             explanation=predicted, line=f"I {predicted} because I tried to {action}."))
        # Online learned world & social predictors (Pillar 3).
        wp = self.world_predictor()
        weather = self.world.conditions[1]
        energy_delta = b.energy - view["body"]["energy"]
        wp.observe(action, tile["place"], actual, energy_delta, weather=weather, energy=view["body"]["energy"])
        self.cognition_state["world"] = wp.to_dict()
        if ok:
            self.progress(action, here, person)
        if multisensory:
            from .scene import capture
            if ok and action == "talk" and not m.ended:
                capture(self, reply, person)
            else:
                capture(self)
        self.advance(1)
        if not ok:
            m.experience("failed " + action, -.3, [])
        else:
            if action in ("give", "talk"):
                conflict = manner == "slip" or "disagreed" in b.feedback
                if action == "talk":
                    m.contacts[person] = [m.clock, conflict]
                    m.exchanges[-1]["empathy"] = listen(m, person, b.feedback)
                value = -.55 if conflict else .25
                m.experience(person+" said "+b.feedback, value, [person])
                m.rate("person", person, value)
                sp = self.social_predictor()
                mood_val = self.world.residents.get(person, {}).get("mood", 0.0)
                sp.observe(person, action, "conflict" if conflict else "warm", value, mood=mood_val)
                self.cognition_state["social"] = sp.to_dict()
                if action == "give":
                    gift = item.split("#")[0]
                    m.rate("object", gift, .45 if b.feedback.startswith("liked") else .1)
            elif action == "read":
                m.rate("object", b.studied[-1], .2)
                clue = {"book": "A moon seal fits the eastern gate.",
                        "scroll": "The shrine opens with both moon verses in adolescence."}
                m.experience(clue[b.studied[-1]], .2, [])
            else:
                m.experience(action, .05, [])
            if action == "rest":
                m.drives.rest.satisfy(.6)
        after = self.look()
        if previous == len(m.landmarks) + len(m.discoveries):
            m.boredom = min(1., m.boredom + .08)
            m.drives.curiosity.frustrate(.1*m.boredom)
        achieved = {"visit": bool(after["heard"]), "rest": action == "rest",
                    "wander": action == "walk", "explore": action in ("walk", "pick")}
        m.pursue(ok and achieved[goal])
        return action, ok

    def record(self, kind, target, step, done=False):
        task = next((p for p in self.projects if p["type"] == kind
                     and p["target"] == target), None)
        if task is None:
            task = dict(type=kind, target=target, steps=[], done=False)
            self.projects.append(task)
        if not task["done"] and step not in task["steps"]:
            task["steps"].append(step)
        if done and len(task["steps"]) >= 2:
            task["done"] = True

    def progress(self, action, here, person):
        b = self.body
        if action == "walk":
            key = f"{b.x},{b.y}"
            if key not in self.mind.route:
                self.record("explore", key, "enter", True)
        if action == "pick":
            item = b.bag[-1]
            self.record("fetch", item, "pick", True)
            if use(item) in ("read", "give"):
                kind = "learn" if use(item) == "read" else "deliver"
                self.record(kind, item, "fetch")
        if action in ("read", "give"):
            kind = "learn" if action == "read" else "deliver"
            for task in self.projects:
                if task["type"] == kind and not task["done"]:
                    if action == "give" and task["target"] in b.bag:
                        continue
                    self.record(kind, task["target"], action+" "+(person or "alone"), True)
                    break
        if person and action in ("talk", "give"):
            self.record("befriend", person, "meet")
            self.record("befriend", person, action, action == "talk")

    def advance(self, hours):
        self.lived_hours += hours
        for _ in range(hours):
            self.world.tick()
        self.mind.clock += hours*3600
        self.mind.tick(self.mind.clock)

    def sleep(self, train=False):
        self.advance(8)
        self.body.energy = 16
        today = [e for e in self.mind.causes if e["time"] >= self.mind.clock-86400]
        if today:
            event = next((e for e in today if e["effect"] == "spent item"), today[-1])
            self.mind.alternatives.append(dict(time=event["time"], action=event["action"],
                line=f"If I had waited instead of trying to {event['action']}, " +
                     ("I would still have the item." if event["effect"] == "spent item"
                      else "I would have stayed in place and kept my bag unchanged.")))
        line = self.mind.sleep()
        day = self.lived_hours // 24
        reflect_week(self.mind, day)
        if day > 0:
            ledger = self.chronicle()
            ledger.advance_day(day, self.world.season, self.world.conditions[1])
            self.chronicle_state = ledger.to_dict()
        if train:
            try:
                from .slm.growth import learn
            except ImportError:
                return line + " I needed a quiet night."
            learn(self.mind, self.learning, self.lived_hours//24)
            self.mind.stage = self.learning.get("stage", 0)
        return line

    def save(self, path):
        checkpoint(Path(path), asdict(self))

    @classmethod
    def load(cls, path):
        data = resume(Path(path))
        if "world" not in data:
            return cls(mind=restore(data))
        data["mind"].setdefault("stage", data["learning"].get("stage", 0))
        return cls(World(**data["world"]), Body(**data["body"]),
                   restore(data["mind"]), data["learning"], data.get("projects", []), data.get("lived_hours", 0),
                   Journey(**data.get("journey", {})),
                   data.get("cognition_state", {}), data.get("chronicle_state", {}))


def decide(view, mind, goal, projects, stage, intent=None, ferry=False):
    b = view["body"]
    if b["energy"] < 2 or goal == "rest":
        return "rest"
    here = f'{b["x"]},{b["y"]}'
    if ferry and view["seen"][here]["place"] == "market":
        return "rest"
    if view["touch"]:
        return "pick"
    pending = {(p["type"], p["target"]) for p in projects if not p["done"]}
    if any(("learn", k) in pending for k in b["bag"]):
        return "read"
    name = view["seen"][here]["person"]
    delivering = any(("deliver", k) in pending for k in b["bag"])
    def wants_contact(person):
        if person not in mind.contacts:
            return True
        previous, conflict = mind.contacts[person]
        elapsed = (mind.clock-previous)/3600
        affinity = mind.preferences.get(person, 0.) + mind.trust.get(person, 0.)
        wait = 60 if conflict else 36 - 12*affinity
        return elapsed >= wait and (mind.drives.attachment.level >= .25 or elapsed >= 96)

    values = weigh(mind)
    if name and wants_contact(name) and max(values, key=values.get) == "freedom of mind":
        return "rest"
    if name and wants_contact(name):
        return "talk"
    if name and delivering and not mind.contacts.get(name, [0, False])[1]:
        return "give"

    # Search known paths to a visible opportunity or an unexplored edge.
    queue = deque([(b["x"], b["y"], None)])
    seen = {here}
    ready = stage >= 2 and {"book", "scroll"} <= set(b["studied"])
    choices = []
    last = {key: i for i, key in enumerate(mind.route)}
    while queue:
        x, y, first = queue.popleft()
        for direction, (dx, dy) in enumerate(DIRECTIONS):
            u, v = x+dx, y+dy
            key = f"{u},{v}"
            if key in seen or not (0 <= u < SIZE and 0 <= v < SIZE):
                continue
            seen.add(key)
            tile = mind.landmarks.get(key)
            heading = direction if first is None else first
            if tile is None:
                choices.append((-.5 if mind.boredom > .6 else 2, heading))
                continue
            if tile["place"] in ("wall", "river"):
                continue
            if ferry and tile["place"] == "market":
                choices.append((-2, heading))
            if tile["place"] == "gate":
                if ready:
                    choices.append((-1, heading))
                continue
            if (tile["person"] and mind.drives.attachment.level > .55
                    and wants_contact(tile["person"])):
                choices.append((3 - .2*mind.trust.get(tile["person"], 0.), heading))
            if delivering and intent and intent.get("stop") == key:
                choices.append((0, heading))
            if tile.get("work"):
                choices.append((4 + last.get(key, 0), heading))
            if tile["items"] or (key in view["seen"] and tile["person"] and
                                 (wants_contact(tile["person"]) or (delivering and
                                  not mind.contacts.get(tile["person"], [0, False])[1]))):
                choices.append((0, heading))
            elif ("explore", key) in pending:
                choices.append((1, heading))
            queue.append((u, v, heading))
    if choices:
        direction = min(choices, key=lambda pair: pair[0])[1]
        if direction != b["facing"]:
            return "turn"
    dx, dy = DIRECTIONS[b["facing"]]
    ahead = view["seen"].get(f'{b["x"]+dx},{b["y"]+dy}')
    if not ahead or ahead["place"] in ("wall", "river"):
        return "turn"
    if ahead["place"] == "gate":
        return "unlock" if ready else "turn"
    return "open" if ahead["place"] == "door" else "walk"
