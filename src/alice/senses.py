from .world import SIZE, affordances
from .body import DIRECTIONS


def observe(b, world):
    light, weather, sound = world.conditions
    reach = 1 if light == "night" or weather == "rain" else 2
    dx, dy = DIRECTIONS[b.facing]
    seen, heard, touch = {}, [], []
    villagers = world.villagers
    for x in range(SIZE):
        for y in range(SIZE):
            u, v = x-b.x, y-b.y
            distance = abs(u)+abs(v)
            person = villagers.get((x, y))
            if person and distance <= 1:
                heard.append(person)
            if distance and not (distance <= reach and u*dx+v*dy >= abs(u*dy-v*dx)):
                continue
            if distance == 2 and world.place((b.x+dx, b.y+dy)) in ("wall", "door", "gate"):
                continue
            items = [k for k, p in world.objects.items() if p == [x, y]]
            if not distance:
                touch = items
            seen[f"{x},{y}"] = dict(place=world.place((x, y)), items=items, person=person,
                                      work=world.work.get(f"{x},{y}"),
                                      uses={k: affordances(k, world.season) for k in items})
    return dict(season=world.season, light=light, weather=weather, sound=sound, seen=seen,
                heard=heard, touch=touch, body=b.sense())


def render(view):
    b = view["body"]
    def cell(x, y):
        if (x, y) == (b["x"], b["y"]):
            return ">v<^"[b["facing"]]
        tile = view["seen"].get(f"{x},{y}")
        if not tile:
            return "?"
        return "@" if tile["person"] else {
            "gate": "X", "wall": "#", "door": "+", "open": "/", "river": "~", "bridge": "="
        }.get(tile["place"], tile["place"][0])
    return "\n".join(" ".join(cell(x, y) for x in range(SIZE)) for y in range(SIZE))
