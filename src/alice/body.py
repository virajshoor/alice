from .world import USES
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

    def act(self, action, world):
        if action == "rest":
            self.energy = min(16, self.energy + 5)
            return True
        cost = 2 if action == "walk" else 1
        if self.energy < cost:
            return False
        self.energy -= cost
        if action == "turn":
            self.facing = (self.facing + 1) % 4
        if action in ("walk", "open"):
            dx, dy = DIRECTIONS[self.facing]
            target = self.x+dx, self.y+dy
            place = world.place(target)
            if action == "open":
                if place != "door":
                    return False
                world.opened.append(list(target))
                return True
            if place in ("wall", "river", "door"):
                return False
            self.x += dx
            self.y += dy
        if action == "read":
            return any(USES.get(item) == "read" for item in self.bag)
        if action in ("talk", "give"):
            name = world.villagers.get((self.x, self.y))
            if not name:
                return False
            record = world.residents[name]
            if action == "give":
                gift = next((k for k in self.bag if USES.get(k) == "give"), None)
                if not gift:
                    return False
                self.bag.remove(gift)
                record["gifts"].append(gift)
            else:
                record["conversations"].append([world.hour, "Alice", world.season])
            record["trust"] = min(1., record["trust"] + (.25 if action == "give" else .1))
            return True
        if action == "pick":
            for item, pos in world.objects.items():
                if pos == [self.x, self.y]:
                    self.bag.append(item)
                    del world.objects[item]
                    return True
            return False
        return action in ("walk", "turn")
