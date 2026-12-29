"""First-person village scenes projected onto a shared 360 by 180 canvas."""

from html import escape
from math import cos, hypot, radians, sin

from .village import leaks


def _label(value, default):
    label = " ".join(str(value).split())
    return default if not label or leaks(label) else label


def _locations(entries):
    for key, value in entries.items():
        if isinstance(key, tuple):
            yield value, key
            continue
        point = value.get("pos") if isinstance(value, dict) else getattr(value, "pos", value)
        if isinstance(point, (tuple, list)) and len(point) == 2:
            yield key, point


def _scene(world, pos, facing, mood):
    hour = world.hour % 24
    light = "day" if 7 <= hour < 17 else "dusk" if 5 <= hour < 20 else "night"
    weather = str(world.weather if hasattr(world, "weather") else world.conditions[1])
    season = str(getattr(world, "season", ""))
    angle = radians(facing)
    c, s = cos(angle), sin(angle)

    def project(point):
        dx, dy = point[0] - pos[0], point[1] - pos[1]
        depth, side = dx*c + dy*s, dy*c - dx*s
        distance = hypot(dx, dy)
        if distance <= 9 and abs(side) <= depth + .001:
            return distance, round(180 + 150*side/max(1, depth))

    people = []
    residents = getattr(world, "residents", None) or getattr(world, "villagers", {})
    for name, point in _locations(residents):
        view = project(point)
        if view:
            distance, x = view
            expression, posture = {
                "happy": ("smiling", "waving"), "sad": ("pensive", "stooped"),
                "curious": ("bright", "leaning"),
            }.get(mood, ("gentle", "standing"))
            people.append((x, dict(name=_label(name, "Neighbor"), distance=round(distance, 2),
                                   expression=expression, posture=posture)))
    people.sort(key=lambda pair: pair[1]["distance"])

    features = {}
    for field in ("cells", "landmarks", "objects", "items"):
        for name, point in _locations(getattr(world, field, {}) or {}):
            features[tuple(point)] = "item" if field in ("objects", "items") else str(name)
    scenery = []
    river = False
    for dx in range(-9, 10):
        for dy in range(-9, 10):
            point = pos[0]+dx, pos[1]+dy
            view = project(point)
            if not view and hypot(dx, dy) > 2:
                continue
            kind = world.place(point)
            feature = features.get(point, kind)
            if "river" in (kind, feature):
                river = True
            if view and view[0] and feature not in (None, "lane", "river", "grass", "path"):
                scenery.append((*view, str(feature)))
    # Keep the closest silhouette in each horizontal slice.
    slices = {}
    for entry in sorted(scenery):
        slices.setdefault(entry[1] // 44, entry)
    scenery = list(slices.values())
    sky = {"day": "Sunlight", "dusk": "Amber light", "night": "Moonlight"}[light]
    subject = {"rain": "Rain", "snow": "Snow"}.get(weather, sky)
    place = _label(world.place(pos), "village")
    caption = _label(f"{subject} falls on the {place}.", "The air is still.")
    return light, weather, season, people, sorted(scenery, reverse=True), river, caption


def render_25d_frame(world, pos=(0, 0), facing=0, *, mood="calm", holding=None,
                     width=48, height=16):
    light, weather, season, people, scenery, river, caption = _scene(world, pos, facing, mood)
    horizon = height // 2
    rows = [[" "] * width for _ in range(height)]

    def put(x, y, text):
        if 0 <= y < height:
            for i, char in enumerate(text, x):
                if 0 <= i < width:
                    rows[y][i] = char

    for y in range(horizon):
        for x in range(width):
            if (x*13 + y*7) % 19 == 0:
                put(x, y, {"rain": "/", "snow": "*"}.get(weather, "." if light == "night" else " "))
    put(width//5, 1, ")" if light == "night" else "(O)")
    put(width*2//3, 2, " .--.__")
    put(width*2//3, 3, "(___.-')")
    put(0, horizon, ("." if season == "winter" else "_") * width)
    for y in range(horizon+1, height-1):
        spread = (y-horizon)*width//max(height, 1)
        put(width//2-spread, y, "/")
        put(width//2+spread, y, "\\")
    if river:
        put(0, horizon+2, "~=~ " * (width//4))
        put(1, horizon+3, " ~~  " * (width//5))
    for d, x, kind in scenery:
        x = x*width//360
        y = horizon + int(5/(1+d))
        ink = "." if d > 6 else "+" if d > 3 else "#"
        if kind == "item":
            put(x, y, "*")
        elif kind in ("tree", "forest", "garden"):
            put(x-1, y-1, "/^\\")
            put(x, y, "|")
        else:
            n = 1+int(4/(1+d))
            put(x-n, y-n, "/" + "_"*(2*n-1) + "\\")
            for i in range(n):
                put(x-n, y-i, "|" + ink*(2*n-1) + "|")
    if people:
        x, person = people[0]
        x = x*width//360
        for i, line in enumerate((" o ", "/|\\", "/ \\")):
            put(x-1, horizon+i, line)
        tag = "{name} [{expression}, {posture}]".format(**person)
        put(0, height-3, tag)
    if holding is not None:
        item = "<" + _label(holding, "bundle") + ">"
        put(max(0, width-len(item)), height-2, item)
    put(0, height-1, caption)
    return dict(ascii="\n".join("".join(row).rstrip() for row in rows),
                lighting=light, weather=weather, visible_residents=[p for _, p in people],
                holding=holding, caption=caption)


def render_25d_svg(world, pos=(0, 0), facing=0, *, mood="calm", holding=None,
                   width=360, height=180):
    light, weather, season, people, scenery, river, caption = _scene(world, pos, facing, mood)
    top, bottom, ground = {
        "day": ("#699ec8", "#ffefd0", "#779460"),
        "dusk": ("#725987", "#ffae71", "#595b48"),
        "night": ("#101932", "#47577c", "#263843"),
    }[light]
    if season == "winter":
        ground = "#aabccc"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(width)}" height="{int(height)}" viewBox="0 0 360 180">',
        f'<title>{escape(caption)}</title>',
        f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>',
        '<path fill="url(#sky)" d="M0 0H360V180H0Z"/>',
        f'<circle cx="74" cy="{69 if light == "dusk" else 34}" r="13" fill="#fff3be"/>',
        f'<path fill="{ground}" d="M0 87H360V180H0Z"/>',
        '<path fill="#c8aa85" opacity=".65" d="M175 87H185L278 180H69Z"/>',
    ]
    if river:
        parts.append('<path fill="#5997ad" d="M0 99L360 112V135L0 108Z"/><path stroke="#cef" d="M34 104h26m160 12h42"/>')
    for d, x, kind in scenery:
        scale = 3/(d+2)
        parts.append(f'<g transform="translate({x} {87+40*scale:.2f}) scale({scale:.3f})" opacity="{1-d/16:.2f}">')
        if kind == "item":
            parts.append('<circle r="5" fill="#e4a34a"/>')
        elif kind in ("tree", "garden", "forest"):
            parts.append('<path fill="#334d40" d="M-3 0V-14H-19L0-65L19-14H3V0Z"/>')
        else:
            parts.append('<path fill="#594947" d="M-23 0V-31L0-51L23-31V0Z"/><path fill="#ffd585" d="M-14-23h9v9h-9Z"/>')
        parts.append('</g>')
    for x, person in reversed(people):
        scale = 3/(3+person["distance"])
        mouth = -2 if person["expression"] == "pensive" else 3
        parts.append(f'<g transform="translate({x} {95+53*scale:.2f}) scale({scale:.3f})" fill="#282537"><title>{escape(person["name"])}</title><circle cy="-48" r="10"/><path d="M-12-12L-8-37H8L12-12H7V0H2L0-13L-2 0H-7V-12Z"/><path stroke="#ffdfbf" fill="none" d="M-4-46q4 {mouth} 8 0"/></g>')
    if weather in ("rain", "snow"):
        stroke = "l-3 8" if weather == "rain" else "v1"
        marks = "".join(f"M{i*73%360} {i*47%180}{stroke}" for i in range(95))
        parts.append(f'<path stroke="white" stroke-linecap="round" opacity=".7" d="{marks}"/>')
    if holding is not None:
        label = escape(_label(holding, "bundle"))
        parts.append(f'<rect x="244" y="150" width="110" height="25" rx="8" fill="#392f29"/><text x="299" y="167" text-anchor="middle" fill="ivory" font-size="12">{label}</text>')
    return "".join(parts) + "</svg>"
