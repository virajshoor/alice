from .body import DIRECTIONS


def observe(b, world):
    light, weather, sound = world.conditions
    reach = 1 if light == "night" or weather == "rain" else 2
    dx, dy = DIRECTIONS[b.facing]
    seen, heard, touch = {}, [], []
    for x in range(3):
        for y in range(3):
            u, v = x-b.x, y-b.y
            distance = abs(u)+abs(v)
            person = world.villagers.get((x, y))
            if person and distance <= 1:
                heard.append(person)
            if distance and not (distance <= reach and u*dx+v*dy >= abs(u*dy-v*dx)):
                continue
            items = [k for k, p in world.objects.items() if p == [x, y]]
            if not distance:
                touch = items
            seen[f"{x},{y}"] = dict(place=world.place((x, y)), items=items, person=person)
    return dict(light=light, weather=weather, sound=sound, seen=seen,
                heard=heard, touch=touch, body=b.sense())


def render(view):
    b = view["body"]
    def cell(x, y):
        if (x, y) == (b["x"], b["y"]):
            return ">v<^"[b["facing"]]
        tile = view["seen"].get(f"{x},{y}")
        if not tile:
            return "?"
        return "@" if tile["person"] else tile["place"][0]
    return "\n".join(" ".join(cell(x, y) for x in range(3)) for y in range(3))
