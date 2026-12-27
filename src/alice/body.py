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
        cost = {"walk": 2, "turn": 1, "pick": 1}[action]
        if self.energy < cost:
            return False
        self.energy -= cost
        if action == "turn":
            self.facing = (self.facing + 1) % 4
        if action == "walk":
            dx, dy = DIRECTIONS[self.facing]
            if not (0 <= self.x+dx <= 2 and 0 <= self.y+dy <= 2):
                return False
            self.x += dx
            self.y += dy
        if action == "pick":
            for item, pos in world.objects.items():
                if pos == [self.x, self.y]:
                    self.bag.append(item)
                    del world.objects[item]
                    return True
            return False
        return True
