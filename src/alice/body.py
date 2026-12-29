from .social import encounter
from .world import use, affordances
from dataclasses import dataclass, field, asdict

DIRECTIONS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


@dataclass
class Body:
    x: int = 0
    y: int = 0
    facing: int = 0
    energy: int = 16
    bag: list = field(default_factory=list)
    feedback: str = ""
    studied: list = field(default_factory=list)
    # Interoception & tactile body state (JSON-serializable defaults)
    hunger: float = 0.15
    tiredness: float = 0.10
    warmth: float = 0.55
    exertion: float = 0.0
    balance: float = 1.0
    damage_signal: float = 0.0
    holding: str = ""
    held_by: str = ""

    def sense(self):
        return asdict(self)

    def interoception(self) -> dict:
        """Current internal bodily signals."""
        return {
            "hunger": round(self.hunger, 3),
            "tiredness": round(self.tiredness, 3),
            "warmth": round(self.warmth, 3),
            "exertion": round(self.exertion, 3),
            "balance": round(self.balance, 3),
            "damage_signal": round(self.damage_signal, 3),
            "holding": self.holding,
            "held_by": self.held_by,
        }

    def feel_world(self, world, bumped: bool = False) -> None:
        """Update warmth, balance and interoception from surroundings."""
        light, weather, season = getattr(world, "conditions", ("day", "clear", "spring"))
        place = world.place((self.x, self.y))
        target_warmth = 0.62 if place in ("room", "library", "workshop") else 0.50
        if season == "winter":
            target_warmth -= 0.18
        elif season == "summer":
            target_warmth += 0.12
        if light == "night":
            target_warmth -= 0.07
        if weather == "rain" and place not in ("room", "library", "workshop"):
            target_warmth -= 0.08
        if self.held_by:
            target_warmth += 0.10
        self.warmth = round(max(0.0, min(1.0, self.warmth * 0.7 + target_warmth * 0.3)), 3)
        self.tiredness = round(max(0.0, min(1.0, 1.0 - self.energy / 16.0)), 3)
        self.exertion = round(max(0.0, self.exertion * 0.85), 3)
        if bumped:
            self.balance = round(max(0.2, self.balance - 0.25), 3)
            self.damage_signal = round(min(1.0, max(self.damage_signal, 0.35)), 3)
        else:
            self.balance = round(min(1.0, self.balance + 0.15), 3)
            self.damage_signal = round(max(0.0, self.damage_signal * 0.7), 3)

    def apply_touch(self, event) -> None:
        """Update body state immediately when a touch event arrives."""
        if event.holding:
            self.holding = event.holding
        if event.held_by:
            self.held_by = event.held_by
            self.warmth = round(min(1.0, self.warmth + 0.08), 3)
        if event.kind == "bump":
            self.balance = round(max(0.2, self.balance - 0.25), 3)
        if event.damage_signal > 0:
            self.damage_signal = round(min(1.0, max(self.damage_signal, event.damage_signal)), 3)
        if event.temperature < 0.32:
            self.warmth = round(max(0.0, self.warmth - 0.06), 3)
        elif event.temperature > 0.68:
            self.warmth = round(min(1.0, self.warmth + 0.06), 3)

    def speech_modulation(self) -> dict:
        """How live body state colours pace, tone and spoken cues."""
        pace = 1.0
        cues = []
        if self.tiredness >= 0.65:
            pace -= 0.25
            cues.append("sleepy")
        if self.hunger >= 0.65:
            cues.append("hungry")
        if self.warmth <= 0.32:
            pace -= 0.10
            cues.append("cold")
        elif self.warmth >= 0.78:
            cues.append("warm")
        if self.exertion >= 0.55:
            pace += 0.15
            cues.append("out of breath")
        if self.damage_signal >= 0.25 or self.balance < 0.7:
            cues.append("careful")
        return {
            "pace": round(max(0.5, min(1.5, pace)), 2),
            "cues": cues,
            "willingness": round(max(0.2, 1.0 - 0.35 * self.tiredness - 0.2 * self.damage_signal), 2),
        }

    def act(self, action, world, stage=0):
        self.feedback = ""
        if action == "rest":
            self.energy = min(16, self.energy + 5)
            self.tiredness = round(max(0.0, 1.0 - self.energy / 16.0), 3)
            self.exertion = round(max(0.0, self.exertion - 0.35), 3)
            self.balance = round(min(1.0, self.balance + 0.25), 3)
            self.damage_signal = round(max(0.0, self.damage_signal - 0.25), 3)
            return True
        cost = 2 if action == "walk" else 1
        if self.energy < cost:
            return False
        self.energy -= cost
        self.hunger = round(min(1.0, self.hunger + (0.06 if action == "walk" else 0.03)), 3)
        self.tiredness = round(max(0.0, min(1.0, 1.0 - self.energy / 16.0)), 3)
        self.exertion = round(min(1.0, self.exertion + (0.22 if action == "walk" else 0.08)), 3)
        if action == "turn":
            self.facing = (self.facing + 1) % 4
        if action in ("walk", "open", "unlock"):
            dx, dy = DIRECTIONS[self.facing]
            target = self.x+dx, self.y+dy
            place = world.place(target)
            if action == "unlock":
                if place != "gate" or stage < 2 or not {"book", "scroll"} <= set(self.studied):
                    return False
                world.unlocked = True
                return True
            if action == "open":
                if place != "door":
                    return False
                world.opened.append(list(target))
                return True
            if place in ("wall", "river", "door", "gate"):
                self.feel_world(world, bumped=True)
                return False
            self.x += dx
            self.y += dy
            self.feel_world(world, bumped=False)
        if action in ("eat", "warm"):
            for item in self.bag:
                if action in affordances(item, world.season):
                    self.bag.remove(item)
                    self.energy = min(16, self.energy+5)
                    self.tiredness = round(max(0.0, 1.0 - self.energy / 16.0), 3)
                    if action == "eat":
                        self.hunger = round(max(0.0, self.hunger - 0.45), 3)
                    else:
                        self.warmth = round(min(1.0, self.warmth + 0.25), 3)
                    if self.holding == item or self.holding == item.split("#")[0]:
                        self.holding = ""
                    return True
            return False
        if action == "read":
            for item in self.bag:
                if use(item) == "read" and item not in self.studied:
                    self.studied.append(item)
                    return True
            return False
        if action in ("talk", "give"):
            name = world.villagers.get((self.x, self.y))
            if not name:
                return False
            gift = None
            if action == "give":
                gift = next((k for k in self.bag if use(k) == "give"), None)
                if not gift:
                    return False
                self.bag.remove(gift)
                if self.holding == gift or self.holding == gift.split("#")[0]:
                    self.holding = ""
            self.feedback = encounter(world, name, gift)
            if "offered a keepsake" in self.feedback:
                self.bag.append(name+" keepsake")
                self.holding = name + " keepsake"
            return True
        if action == "pick":
            for item, pos in world.objects.items():
                if pos == [self.x, self.y]:
                    self.bag.append(item)
                    self.holding = item.split("#")[0]
                    del world.objects[item]
                    world.expiry.pop(item, None)
                    return True
            return False
        return action in ("walk", "turn")
