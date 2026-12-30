"""Coordinate the organs independently of speech."""
from dataclasses import dataclass, field
from time import time
from .affect import Affect, clamp
from .drives import Drives
from .memory import Episode, Memory
from .village import heard
from .self_model import SelfModel


@dataclass
class Mind:
    """All durable state, including the conversation boundary."""
    affect: Affect = field(default_factory=Affect)
    memory: Memory = field(default_factory=Memory)
    drives: Drives = field(default_factory=Drives)
    self_model: SelfModel = field(default_factory=SelfModel)
    stage: int = 0
    ended: bool = False
    encounters: list = field(default_factory=list)
    gallery: dict = field(default_factory=dict)
    chart: dict = field(default_factory=dict)
    dialogue: list = field(default_factory=list)
    away: str = ""
    journal: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    models: dict = field(default_factory=dict)
    plans: dict = field(default_factory=dict)
    causes: list = field(default_factory=list)
    alternatives: list = field(default_factory=list)
    strict: bool = False
    courtesy: dict = field(default_factory=dict)
    exchanges: list = field(default_factory=list)
    contacts: dict = field(default_factory=dict)
    checks: list = field(default_factory=list)

    clock: float | None = None
    goals: list[dict] = field(default_factory=list)
    trust: dict[str, float] = field(default_factory=dict)
    preferences: dict[str, float] = field(default_factory=dict)
    openness: float = .5

    observations: dict = field(default_factory=dict)
    revisions: list = field(default_factory=list)
    evidence: dict = field(default_factory=dict)
    boredom: float = 0.
    discoveries: list = field(default_factory=list)
    dream: str = ""
    topics: dict = field(default_factory=dict)
    bindings: list = field(default_factory=list)
    replay_stats: dict = field(default_factory=dict)
    curiosity_projects: list = field(default_factory=list)
    thoughts: list = field(default_factory=list)

    def revise(self, claim, value):
        if claim in self.observations and self.observations[claim] != value:
            self.revisions.append(dict(time=self.clock, claim=claim,
                                       before=self.observations[claim], after=value))
        self.observations[claim] = value

    def rate(self, kind, name, value):
        entry = self.evidence.setdefault(kind, {}).setdefault(name, [0., 0])
        entry[0] += value
        entry[1] += 1

    def favourites(self):
        result = {}
        for kind, entries in self.evidence.items():
            # Two neutral observations shrink the influence of a single encounter.
            name = max(entries, key=lambda k: entries[k][0]/(entries[k][1]+2))
            total, count = entries[name]
            result[kind] = dict(name=name, count=count, total=total, score=total/(count+2))
        return result

    def choose(self, suggestion=None):
        need = self.drives.strongest()
        action = dict(rest="rest", curiosity="explore", attachment="visit",
                      autonomy="wander")[need]
        if suggestion is not None and (self.ended or suggestion != action):
            return False
        if not self.goals or self.goals[-1]["status"] != "pursued":
            self.goals.append(dict(action=action, status="pursued", attempts=0))
        return self.goals[-1]["action"] == action

    def pursue(self, success):
        goal = self.goals[-1]
        goal["attempts"] += 1
        if success:
            goal["status"] = "completed"
            need = dict(rest="rest", explore="curiosity", visit="attachment",
                        wander="autonomy")[goal["action"]]
            if need != "autonomy":
                self.drives.levels()[need].satisfy(.4)
        elif goal["attempts"] >= 4:
            goal["status"] = "abandoned"

    def appraise(self, cue, people):
        familiarity = self.preferences.get(cue, 0.)
        value = (.25*self.drives.curiosity.level + .2*familiarity
                 + (.3*self.drives.attachment.level if people else 0.)
                 - .3*self.drives.rest.level - (.15 if "rain" in cue else 0))
        self.experience(cue, value, people)
        self.preferences[cue] = clamp(familiarity + .1*value)

    def sleep(self):
        now = time() if self.clock is None else self.clock
        episodes = self.memory.episodes
        stats = self.memory.replay(now=now, max_items=6)
        self.replay_stats = stats
        scenes = list(dict.fromkeys(e.text for e in sorted(
            episodes[-48:], key=lambda e: -e.salience) if e.source == "experience"))
        # Weave recent multimodal sensory detail into the dream when present
        sensory_note = ""
        if self.bindings:
            last_b = self.bindings[-1]
            b_place = last_b.get("place", "")
            b_tex = last_b.get("touch", {}).get("texture", "")
            if b_place and b_tex:
                sensory_note = f" The {b_place} felt like {b_tex}."
        if len(scenes) > 1:
            self.dream = f"I dreamed that {scenes[0]} led me through a door to {scenes[1]}.{sensory_note}"
        else:
            self.dream = "I remember " + (scenes[0] if scenes else "nothing") + "."
        for event in episodes:
            if now - event.time >= 86400:
                event.valence *= .95
        self.memory.consolidate()
        self.drives.rest.satisfy(1.)
        line = self.dream
        self.self_model.narrative.append(line)
        return line

    def curiosity_question(self, world=None) -> str:
        """Generate a fresh, novelty-seeking in-world question from current experience."""
        asked = {q.get("question", "") for q in self.questions}
        candidates = []
        if world is not None:
            light, weather, season = getattr(world, "conditions", ("day", "clear", "spring"))
            candidates.append(f"What changes along the river bank when {season} brings {weather} skies?")
            for pos, name in sorted(getattr(world, "villagers", {}).items()):
                place = world.place(pos)
                candidates.append(f"What is {name} working on near the {place} today?")
        for item in reversed(self.discoveries[-6:]):
            thing = item.split("#")[0]
            candidates.append(f"Where did this {thing} come from before reaching the village?")
        for place in ("bridge", "well", "market", "garden", "library", "workshop"):
            candidates.append(f"What new sounds or traces might I notice at the {place}?")
        chosen = next((c for c in candidates if c not in asked), candidates[0])
        chosen = heard(chosen)
        self.questions.append(dict(time=self.clock or 0.0, item="curiosity", question=chosen))
        return chosen

    def choose_curiosity_project(self, world=None) -> dict | None:
        """When boredom builds, initiate a self-chosen in-world exploration project."""
        if self.boredom < 0.4 and world is None:
            return None
        existing = {p["title"] for p in self.curiosity_projects}
        season = getattr(world, "season", "spring") if world is not None else "spring"
        ideas = [
            ("Watch the river bank", "river", f"Listen to how the water shifts in {season} and trace the bank."),
            ("Sketch market colours", "market", "Compare the cloth awnings, voices and fresh goods at the stalls."),
            ("Count garden blooms", "garden", f"Check which flowers and herbs grow near the soil in {season}."),
            ("Listen by the old well", "well", "Notice echoes, footsteps and cool stone around the well."),
            ("Read quietly in the library", "library", "Look for old stories about the hills beyond Reedwick."),
            ("Learn timber craft at the workshop", "workshop", "Watch how warm cedar is shaped and fitted together."),
        ]
        for title, place, detail in ideas:
            if title not in existing:
                proj = {
                    "title": title,
                    "place": place,
                    "detail": detail,
                    "started_at": self.clock or 0.0,
                    "boredom_before": round(self.boredom, 3),
                    "status": "active",
                }
                self.curiosity_projects.append(proj)
                self.boredom = round(max(0.0, self.boredom - 0.35), 3)
                return proj
        return None

    def tick(self, now: float) -> None:
        """Advance both clocks."""
        self.affect.tick(now)
        self.drives.tick(now)

    def experience(self, text: str, p: float, people: list[str]) -> None:
        """Store event polarity separately from accumulated affect."""
        text = heard(text)
        people = [heard(person) for person in people]
        now = time() if self.clock is None else self.clock
        self.tick(now)
        p = clamp(p)
        self.affect.appraise(p, .6)
        self.memory.episodes.append(Episode(text, p, people.copy(), now, feeling=self.affect.label()))
        self.openness = min(.8, max(.2, self.openness + .005*p))
        for person in people:
            trust = self.trust.get(person, 0.)
            self.trust[person] = clamp(trust + p*(.04 if p > 0 else .2))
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

    last_view: dict = field(default_factory=dict)
    landmarks: dict = field(default_factory=dict)
    route: list = field(default_factory=list)
    feelings: dict = field(default_factory=dict)

    def perceive(self, view):
        b = view["body"]
        here = f'{b["x"]},{b["y"]}'
        novel = False
        for key, tile in view["seen"].items():
            if key not in self.landmarks:
                novel = True
            for item in tile["items"]:
                if tile["person"]:
                    from .reasoning import witness
                    witness(self.models, tile["person"], item, key)
                if item not in self.discoveries:
                    self.discoveries.append(item)
                    if self.drives.curiosity.level > .5:
                        thing = item.split("#")[0]
                        self.questions.append(dict(time=self.clock, item=item,
                            question=f"Who brought the {thing} to the {tile['place']}?"))
                    novel = True
            if tile.get("work"):
                self.revise("goods available at "+key, bool(tile["items"]))
            if tile["place"] in ("door", "open", "gate"):
                self.revise("passable at "+key, tile["place"] == "open")
        if novel:
            self.boredom = 0.
        self.landmarks.update(view["seen"])
        if not self.route or self.route[-1] != here:
            self.route.append(here)
        place = self.landmarks[here]["place"]
        cue = " ".join([place, view["weather"], view["sound"], *view["heard"], *view["touch"]])
        if self.last_view == view:
            return
        self.last_view = view
        self.appraise(cue, view["heard"])
        self.rate("place", place, self.memory.episodes[-1].valence)
        for name in view["heard"]:
            self.preferences[name] = clamp(.9*self.preferences.get(name, 0.)
                                           + .1*self.affect.valence)
        self.feelings[place] = .8*self.feelings.get(place, 0.) + .2*self.affect.valence
