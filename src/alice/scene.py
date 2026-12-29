"""First-person strips and a graph built from visited ground."""
from math import cos, sin, radians
from collections import deque
from .world import NAMES, PLACES

BLOCK = {"wall", "gate", "door"}
PALETTE = {name: (50+i*37%190, 50+i*71%190, 50+i*101%190)
           for i, name in enumerate((*NAMES, *PLACES.values(), "book", "flower",
                                     "cup", "apple", "scroll", "shell", "bridge",
                                     "door", "wall", "gate", "river", "tree"))}


def ground(world, p):
    x, y = p
    kind = world.place(p)
    if kind == "lane" and x in (5, 7):
        kind = "bank"
    if kind == "lane" and x == 4:
        kind = "stairs"
    z = -1 if kind == "river" else 2 if x < 4 else 1 if x == 4 else 0
    return kind, z, kind in ("room", "library", "workshop")


def visit(chart, world, p):
    kind, z, inside = ground(world, p)
    chart[str(p)] = [kind, z, inside]


def route(chart, start, end, blocked=()):
    queue = deque([[start]])
    seen = set(blocked)
    while queue:
        path = queue.popleft()
        p = x, y = path[-1]
        if p in seen or str(p) not in chart:
            continue
        kind, z, _ = chart[str(p)]
        if kind in BLOCK or kind == "river":
            continue
        if p == end:
            return path
        seen.add(p)
        for q in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
            if str(q) in chart and abs(chart[str(q)][1]-z) <= 1:
                queue.append(path+[q])
    return []


def view(world, pos, angle, fov=80, width=81, height=32):
    light, weather, _ = world.conditions
    gain = (.33 if light == "night" else 1) * (.7 if weather == "rain" else 1)
    def shade(rgb):
        return tuple(round(c*gain) for c in rgb)
    sky, grass = shade((150,210,245)), shade((87,135,70))
    frame = [[(None, sky if y < height//2 else grass, None)
              for _ in range(width)] for y in range(height)]
    people = world.villagers
    items = {tuple(p): k.split("#")[0] for k,p in world.objects.items() if p is not None}
    for col in range(width):
        a = radians(angle+fov*((col+.5)/width-.5))
        for step in range(1, int(100*gain)):
            d = step/12
            u, v = pos[0]+d*cos(a), pos[1]+d*sin(a)
            p = round(u), round(v)
            if p == pos:
                continue
            kind = world.place(p)
            offset = max(abs(u-p[0]), abs(v-p[1]))
            label = kind if kind in BLOCK else None
            if offset < .42 and kind in PLACES.values():
                label = kind
            if offset < .26:
                label = people.get(p, items.get(p, label))
            if label:
                span = max(1, int(height*.48/d))
                mid = height//2
                for row in range(max(0,mid-span), min(height,mid+span)):
                    frame[row][col] = d, shade(PALETTE.get(label,(151,90,60))), label
                break
    return frame


def recognise(frame, gallery, learn=False):
    # Match illuminated colour ratios. Object IDs only supervise enrollment.
    found = set()
    for depth, rgb, label in frame[len(frame)//2]:
        if depth is None:
            continue
        signature = ",".join(str(round(c/max(rgb)*100)) for c in rgb)
        if learn:
            gallery[signature] = label
        if signature in gallery:
            found.add(gallery[signature])
    return sorted(found)


def render(frame, ppm=False):
    if ppm:
        return f"P3\n{len(frame[0])} {len(frame)}\n255\n" + "\n".join(
            " ".join(str(c) for _, rgb, _ in row for c in rgb) for row in frame)
    return "\n".join("".join(" .:-=+*#%@"[int(sum(rgb)/77)] for _,rgb,_ in row)
                     for row in frame)


def capture(life, line="", speaker=None):
    from .slm.acoustic import sound, hear
    from .village import heard
    from .body import DIRECTIONS
    body, world, mind = life.body, life.world, life.mind
    if life.journey.itinerary:
        raise ValueError("Village observations only")
    p = body.x, body.y
    visit(mind.chart, world, p)
    frame = view(world, p, body.facing*90)
    visible = recognise(frame, mind.gallery, learn=True)
    dx, dy = DIRECTIONS[body.facing]
    mix = sound("river", 0, abs(body.x-6)+2)+sound("birds", 1, 4)
    mix += sound("market", 0, abs(body.x-8)+abs(body.y-5)+2)
    mix += sound("footsteps", 0, 3)
    if speaker == "Viraj":
        mix += sound(speaker, 0, 4)
    elif speaker:
        x,y = next(q for q,n in world.villagers.items() if n == speaker)
        x,y = x-body.x,y-body.y
        mix += sound(speaker, y*dx-x*dy, x*dx+y*dy)
    audio = hear(mix)
    event = dict(sight=visible, place=ground(world,p)[0], audio=audio,
                 words=heard(line) if audio.get("voice") == speaker and speaker else "",
                 hour=world.hour)
    mind.encounters.append(event)
    return event


def recall(mind, cue):
    return [e for e in reversed(mind.encounters) if cue in
            [*e["sight"], e["audio"].get("voice"), e["place"]] or
            cue.casefold() in e["words"].casefold()]
