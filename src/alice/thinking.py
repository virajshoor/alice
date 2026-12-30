"""Deterministic private narratives and sketches of remembered village scenes."""

from collections import deque
from copy import deepcopy
from random import Random
import re
from xml.etree import ElementTree as ET

from .body import DIRECTIONS
from .village import heard, leaks

BLOCKED = {"wall", "river", "gate", "door"}


def _label(value):
    # Keep labels on one line and exclude characters forbidden by XML 1.0.
    return heard(" ".join("".join(c for c in str(value) if c.isprintable()
                                   or c.isspace()).split()))


def _here(view):
    b = view.get("body", {})
    return f'{b["x"]},{b["y"]}' if "x" in b and "y" in b else ""


def _current(mind):
    return mind.route[-1] if mind.route else _here(mind.last_view)


def _episode(event):
    return _label(event.get("text", "") if isinstance(event, dict)
                  else getattr(event, "text", event))


class TextThinker:
    """Describe possible choices without taking them or reinforcing memories."""

    def think_text(self, mind, prompt="", speaker="", recalled=None, view=None):
        stage = max(0, min(3, mind.stage))
        result = dict(kind="text", stage=stage, observation="", recall="", weighing="",
                      options=[], conclusion="", monologue="", bypassed=mind.ended)
        if mind.ended:
            return result

        view = view or mind.last_view
        tile = view.get("seen", {}).get(_here(view), mind.landmarks.get(_current(mind), {}))
        topic = mind.topics.get(speaker, {}).get("last", "")
        focus = _label(prompt or topic or tile.get("place") or "the village")
        name = _label(speaker)
        observation = heard(f"{name} said “{focus}”." if name and prompt else f"I wonder about {focus}.")
        if recalled is None:
            recalled = mind.memory.recall(focus, now=mind.clock or 0) or mind.memory.episodes[-1:]
        elif isinstance(recalled, (str, dict)) or hasattr(recalled, "text"):
            recalled = [recalled]
        memory = _episode(next(iter(recalled), ""))
        recall = heard(f"I remember {memory}." if stage and memory else "")
        need = mind.drives.strongest()
        wish = {"rest": "rest", "attachment": "find company", "curiosity": "look closer",
                "autonomy": "choose my own way"}[need]
        mood = _label(mind.affect.label())
        goal = next((_label(g["action"]) for g in reversed(mind.goals)
                     if g.get("status") == "pursued"), "")
        first = goal or ("try something new" if mind.boredom >= .4 and need != "rest" else wish)
        other = "wait a little" if first != "rest" else "keep going"
        upset = bool(name and stage >= 2 and mind.models.get(speaker, {}).get("mood") == "upset")
        if name and stage >= 2:
            other = (f"give {name} space" if upset
                     else f"ask {name} about {_label(topic or focus)}")
        options = [heard(first), heard(other)] if stage >= 2 else []
        weighing = ""
        if stage:
            weighing = heard(f"I feel {mood}. Because I want to {wish}, I should take my time."
                             if need == "rest" else
                             f"I feel {mood}. Because I want to {wish}, I could {first}.")
        if stage >= 2:
            weighing = heard(f"{weighing} Should I {first} or {other}?")
        if stage == 3:
            check = ("Things may have changed since then." if recall
                     else "I have little to go on.")
            review = (f"If {name} wants to talk later, I can listen." if upset else
                      f"If I can't {first}, I can still {other}.")
            weighing = heard(f"{weighing} {check} {review}")
        choice = other if upset else first
        conclusion = heard(f"I'll {choice}.")
        monologue = heard(" ".join(filter(None, (observation, recall, weighing, conclusion))))
        return dict(result, observation=observation, recall=recall, weighing=weighing,
                    options=options, conclusion=conclusion, monologue=monologue)

    def think_step(self, mind, view, goal, action):
        place = view.get("seen", {}).get(_here(view), {}).get("place", "here")
        if isinstance(goal, dict):
            goal = goal.get("action", "")
        return self.think_text(mind, heard(f"whether to {_label(action)} at {_label(place)} "
                                           f"to {_label(goal)}"), view=view)

    def reflect_text(self, mind, topic=""):
        recent = mind.memory.episodes[-1:]
        return self.think_text(mind, topic or (_episode(recent[0]) if recent else "today"))


def _unique(values):
    return list(dict.fromkeys(_label(v) for v in values if v))


def _entities(tile):
    return _unique([tile.get("person"), *tile.get("items", [])])


def _draw(title, rows, *, figures=0):
    """Render the same labeled sketch on paper and in a fixed-width terminal."""
    title = _label(title)
    lines = [title, *map(heard, rows)]
    width = max(320, 24 + 10 * max(map(len, lines)))
    height = 36 + 22 * len(lines)
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      viewBox=f"0 0 {width} {height}")
    ET.SubElement(root, "title").text = title
    ET.SubElement(root, "rect", width="100%", height="100%", rx="12", fill="#fff1d5")
    ET.SubElement(root, "path", d=f"M12 36 Q{width//2} 39 {width-12} 35",
                  stroke="#bd7949", fill="none")
    for index in range(figures):
        x = width - 24 - 26*index
        figure = ET.SubElement(root, "g", stroke="#985637", fill="#e7ac68")
        ET.SubElement(figure, "circle", cx=str(x), cy="55", r="6")
        ET.SubElement(figure, "path", d=f"M{x} 61 l-9 20 h18 Z M{x-4} 81 v10 M{x+4} 81 v10")
    for i, line in enumerate(lines):
        node = ET.SubElement(root, "text", x="12", y=str(26 + 22*i),
                             fill="#854225" if not i else "#59412d",
                             **{"font-family": "monospace", "xml:space": "preserve"})
        node.text = line
    return dict(ascii=heard("\n".join(lines)), svg=ET.tostring(root, encoding="unicode"))


def _scene(title, elements, known, people=()):
    figures = min(len(people), 4)
    if not known:
        rows = ["    ?"]
    elif figures:
        rows = ["  o  " * figures, " /|\\ " * figures, " / \\ " * figures]
    else:
        rows = ["   .  '  .", "  (   *   )", "   '  .  '"]
    rows.extend(heard(f"  * {element}") for element in elements)
    return _draw(title, rows, figures=figures)


def _offset(key, direction):
    x, y = map(int, key.split(","))
    dx, dy = DIRECTIONS[direction % 4]
    return f"{x+dx},{y+dy}"


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for part in value.values():
            yield from _strings(part)
    elif isinstance(value, (list, tuple)):
        for part in value:
            yield from _strings(part)


class VisualThinker:
    def imagine_place(self, mind, place=None):
        here = mind.landmarks.get(_current(mind), {})
        events = mind.encounters + mind.bindings
        if place is None:
            place = here.get("place") or (events[-1].get("place") if events else None)
            if not place and mind.landmarks:
                place = next(reversed(mind.landmarks.values()))["place"]
        tiles = [t for t in mind.landmarks.values() if place and t["place"] == place]
        memories = [e for e in events if place and e.get("place") == place]
        people = _unique(t.get("person") for t in tiles)
        items = _unique(item for t in tiles for item in t.get("items", []))
        sights = _unique(mind.gallery.get(s, s) for e in memories for s in e.get("sight", []))
        elements = _unique(people + items + sights)
        light = next((e["light"] for e in reversed(memories + tiles) if e.get("light")), "")
        if not light and mind.last_view.get("seen", {}).get(_here(mind.last_view), {}).get("place") == place:
            light = mind.last_view.get("light")
        grounded = bool(tiles or memories)
        label = _label(place or "somewhere")
        caption = heard(f"I remember {label}." if grounded else f"I can't picture {label} yet.")
        return dict(kind="visual", mode="place", place=label, elements=elements, people=people,
                    items=items, lighting=_label(light or "unknown"), grounded=grounded,
                    clarity=min(1., .4*grounded + .15*len(elements) + .1*len(memories)),
                    caption=caption, **_scene(label, elements, grounded, people))

    def visualize_route(self, mind, target_place, start_key=None):
        start = start_key or _current(mind)
        tiles = mind.landmarks
        queue = deque([start] if start in tiles and tiles[start]["place"] not in BLOCKED else [])
        parents = {start: None}
        blocked, path = [], []
        while queue:
            key = queue.popleft()
            if tiles[key]["place"] == target_place:
                while key is not None:
                    path.append(key)
                    key = parents[key]
                path.reverse()
                break
            for direction in range(4):
                nxt = _offset(key, direction)
                if nxt in parents or nxt not in tiles:
                    continue
                parents[nxt] = key
                if tiles[nxt]["place"] in BLOCKED:
                    blocked.append(nxt)
                else:
                    queue.append(nxt)
        target = _label(target_place)
        steps = max(0, len(path)-1)
        caption = heard(f"I remember a way to {target} in {steps} steps." if path
                        else f"I don't know a way to {target}.")
        marks = dict.fromkeys(blocked, "#")
        marks.update(dict.fromkeys(path, "*"))
        if start in tiles:
            marks[start] = "S"
        if path:
            marks[path[-1]] = "X"
        rows = []
        if marks:
            xs, ys = zip(*(map(int, key.split(",")) for key in marks))
            for y in range(min(ys), max(ys)+1):
                rows.append(" ".join(marks.get(f"{x},{y}", ".") for x in range(min(xs), max(xs)+1)))
        rows.append("S start   X goal   # blocked" if path else "No known path")
        return dict(kind="visual", mode="route", target=target, reachable=bool(path),
                    path=path, steps=steps, blocked_detours=blocked, caption=caption,
                    landmarks_along_way=[_label(tiles[k]["place"]) for k in path],
                    **_draw(target, rows))

    def imagine_from_cue(self, mind, cue):
        word = _label(cue)
        pattern = re.compile(r"(?<!\w)" + re.escape(word) + r"(?!\w)", re.I)
        for source, entries in (("bindings", mind.bindings), ("encounters", mind.encounters),
                                ("landmarks", mind.landmarks.values())):
            for entry in reversed(entries):
                if word and entry.get("place") and any(pattern.search(s) for s in _strings(entry)):
                    scene = self.imagine_place(mind, entry["place"])
                    return dict(scene, mode="cue", cue=word, grounding_source=source,
                                caption=heard(f"{word} reminds me of {scene['place']}."))
        return dict(self.imagine_place(mind, ""), mode="cue", cue=word, grounding_source="none",
                    caption=heard("That brings no picture to mind."))

    def imagine_next_view(self, mind, body=None, action="walk"):
        b = vars(body) if body is not None and not isinstance(body, dict) else body
        b = b or mind.last_view.get("body", {})
        key = _here({"body": b}) or _current(mind)
        facing = b.get("facing", 0)
        if key and action in ("walk", "turn", "left", "right"):
            direction = facing + {"walk": 0, "left": -1}.get(action, 1)
            ahead = _offset(key, direction)
            if action != "walk" or mind.landmarks.get(ahead, {}).get("place") not in BLOCKED:
                key = ahead
        tile = mind.landmarks.get(key, {})
        place = _label(tile.get("place", "unknown"))
        entities = _entities(tile)
        return dict(kind="visual", mode="preview", action=_label(action), expected_place=place,
                    expected_entities=entities, known=bool(tile), focus_key=key,
                    caption=heard(f"I might see {place}." if tile else "I can't picture what comes next."),
                    **_scene(place, entities, bool(tile), [tile["person"]] if tile.get("person") else []))

    @staticmethod
    def compare_visual_expectation(prediction, observed_view):
        seen = observed_view.get("seen", {})
        key = prediction.get("focus_key") or _here(observed_view)
        if prediction.get("action") == "walk":
            key = _here(observed_view) or key
        tile = seen.get(key, {}) if seen else observed_view
        surprises = []
        if not prediction["known"]:
            surprises.append(heard("I had no clear picture."))
        if not tile.get("place"):
            surprises.append(heard("I couldn't see that spot."))
        elif prediction["expected_place"] != _label(tile["place"]):
            surprises.append(heard(f"I found {_label(tile['place'])} there."))
        actual = set(_entities(tile))
        expected = set(prediction["expected_entities"])
        surprises.extend(heard(f"I didn't see {s}.") for s in sorted(expected-actual))
        surprises.extend(heard(f"I also saw {s}.") for s in sorted(actual-expected))
        return dict(matched=not surprises, surprises=surprises,
                    summary=heard(" ".join(surprises) or "It looked as I expected."))


compare_visual_expectation = VisualThinker.compare_visual_expectation


class ThinkingEngine(TextThinker, VisualThinker):
    @staticmethod
    def thinking_eval(seed=0):
        return thinking_eval(seed)

    def think(self, mind, prompt="", speaker="", recalled=None, view=None, body=None,
              cue="", target_place=None):
        text = self.think_text(mind, prompt, speaker, recalled, view)
        visual = None
        if not text["bypassed"]:
            if target_place is not None:
                visual = self.visualize_route(mind, target_place)
            elif cue:
                visual = self.imagine_from_cue(mind, cue)
            elif body is not None:
                visual = self.imagine_next_view(mind, body)
            else:
                visual = self.imagine_place(mind)
        result = dict(time=mind.clock or 0, stage=text["stage"],
                      trigger=_label(prompt or cue or target_place or "quiet"), text=text, visual=visual)
        if not text["bypassed"] and hasattr(mind, "thoughts"):
            mind.thoughts.append(deepcopy(result))
            del mind.thoughts[:-64]
        return result


def thinking_eval(seed=0):
    from .body import Body
    from .mind import Mind

    engine = ThinkingEngine()
    item = Random(seed).choice(["pear", "rose"])
    mind = Mind(clock=0, route=["0,0"], landmarks={
        "0,0": dict(place="room"), "1,0": dict(place="garden", items=[item])},
        bindings=[dict(place="garden", sound={"source": "birds"}, sight=[item])])
    stages = []
    for stage in range(4):
        mind.stage = stage
        stages.append(engine.think_text(mind, item, recalled=["a sunny morning"]))
    place = engine.imagine_place(mind, "garden")
    route = engine.visualize_route(mind, "garden")
    cue = engine.imagine_from_cue(mind, "birds")
    preview = engine.imagine_next_view(mind, Body())
    comparison = compare_visual_expectation(preview, {"seen": mind.landmarks})
    mind.ended = True
    bypass = engine.think(mind, "AI")
    visuals = [place, route, cue, preview]
    svg_valid = all(ET.fromstring(v["svg"]).tag == "{http://www.w3.org/2000/svg}svg"
                    for v in visuals)
    hits = sum(len(leaks(s)) for s in _strings([stages, visuals, comparison, bypass]))
    return dict(stages=stages, bypassed=bypass["text"]["bypassed"], place=place, route=route,
                cue=cue, preview=preview, comparison=comparison, svg_valid=svg_valid, leak_hits=hits)
