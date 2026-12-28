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

    def sense(self):
        return asdict(self)

    feedback: str = ""
    studied: list = field(default_factory=list)

    def act(self, action, world, stage=0):
        self.feedback = ""
        if action == "rest":
            self.energy = min(16, self.energy + 5)
            return True
        cost = 2 if action == "walk" else 1
        if self.energy < cost:
            return False
        self.energy -= cost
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
                return False
            self.x += dx
            self.y += dy
        if action in ("eat", "warm"):
            for item in self.bag:
                if action in affordances(item, world.season):
                    self.bag.remove(item)
                    self.energy = min(16, self.energy+5)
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
            self.feedback = encounter(world, name, gift)
            if "offered a keepsake" in self.feedback:
                self.bag.append(name+" keepsake")
            return True
        if action == "pick":
            for item, pos in world.objects.items():
                if pos == [self.x, self.y]:
                    self.bag.append(item)
                    del world.objects[item]
                    world.expiry.pop(item, None)
                    return True
            return False
        return action in ("walk", "turn")
