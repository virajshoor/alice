"""Simulation boundary. Only observations and action feedback enter the mind."""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from .body import Body, DIRECTIONS
from .world import World
from .senses import observe
from .mind import Mind
from .persistence import restore


@dataclass
class Life:
    world: World = field(default_factory=World)
    body: Body = field(default_factory=Body)
    mind: Mind = field(default_factory=Mind)
    learning: dict = field(default_factory=dict)

    lived_hours: int = 0

    def __post_init__(self):
        m = self.mind
        if m.clock is None:
            if m.memory.episodes or m.ended:
                m.clock = max(m.affect.updated, m.drives.updated)
            else:
                m.clock = m.affect.updated = m.drives.updated = self.world.hour*3600

    def look(self):
        view = observe(self.body, self.world)
        self.mind.perceive(view)
        return view

    def step(self, action=None):
        m, b = self.mind, self.body
        view = self.look()
        m.choose()
        goal = m.goals[-1]["action"]
        if action is None:
            action = decide(view, m, goal)
        ok = b.act(action, self.world)
        self.advance(1)
        if not ok:
            m.experience("failed " + action, -.3, [])
        else:
            m.experience(action, .05, [])
            if action == "rest":
                m.drives.rest.satisfy(.6)
        after = self.look()
        achieved = {"visit": bool(after["heard"]), "rest": action == "rest",
                    "wander": action == "walk", "explore": action in ("walk", "pick")}
        m.pursue(ok and achieved[goal])
        return action, ok

    def advance(self, hours):
        self.lived_hours += hours
        self.world.hour += hours
        self.mind.clock += hours*3600
        self.mind.tick(self.mind.clock)

    def sleep(self, train=False):
        self.advance(8)
        self.body.energy = 16
        line = self.mind.sleep()
        if train:
            try:
                from .slm.growth import learn
            except ImportError:
                return line + " Training unavailable."
            learn(self.mind, self.learning, self.lived_hours//24)
        return line

    def save(self, path):
        target = Path(path)
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), allow_nan=False))
        tmp.replace(target)

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text())
        if "world" not in data:
            return cls(mind=restore(data))
        return cls(World(**data["world"]), Body(**data["body"]),
                   restore(data["mind"]), data["learning"], data.get("lived_hours", 0))


def decide(view, mind, goal):
    b = view["body"]
    if b["energy"] < 2 or goal == "rest":
        return "rest"
    if view["touch"] and goal == "explore":
        return "pick"
    dx, dy = DIRECTIONS[b["facing"]]
    ahead = f'{b["x"]+dx},{b["y"]+dy}'
    if ahead not in view["seen"]:
        return "turn"
    # Prefer an unseen right-hand path over a familiar stretch.
    right = f'{b["x"]-dy},{b["y"]+dx}'
    if (goal == "explore" and mind.openness >= .5 and ahead in mind.route
            and right in mind.landmarks and right not in mind.route):
        return "turn"
    if goal == "visit" and any(t["person"] for t in view["seen"].values()):
        if not view["seen"][ahead]["person"] and not view["heard"]:
            return "turn"
    return "walk"
