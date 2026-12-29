"""Sight, memory and attention in the village."""
from collections import Counter

import numpy as np

from .. import scene
from ..world import World


EFFORT_MODES = {"glance": (41, 16, 2), "normal": (81, 32, 1), "squint": (121, 48, 1)}


def _rgb(frame):
    return np.array([[pixel[1] for pixel in row] for row in frame], dtype=float)


def degrade_frame(frame, light="day", weather="clear", seed=0):
    rgb = _rgb(frame)
    if weather == "rain":
        rng = np.random.default_rng(seed)
        h, w = rgb.shape[:2]
        rgb = .78 * rgb + 15
        for _ in range(max(1, h * w // 64)):
            x, y = rng.integers([w, h])
            rgb[y:y + max(2, h // 6), x] += (24, 27, 32)
    if light == "night":
        rgb *= .55
    colors = np.clip(rgb.round(), 0, 255).astype(int).tolist()
    return [[(d, tuple(color), name) for (d, _, name), color in zip(row, line)]
            for row, line in zip(frame, colors)]


def _unit(v):
    return v / max(1e-9, np.linalg.norm(v))


def extract_regions(frame):
    """Group adjacent rays by range and lower colour, below hats and roofs."""
    h, w = len(frame), len(frame[0])
    rgb = _rgb(frame)
    runs = []
    for x, column in enumerate(zip(*frame)):
        rows = [y for y, pixel in enumerate(column) if pixel[0] is not None]
        if not rows:
            continue
        d = min(column[y][0] for y in rows)
        rows = [y for y in rows if column[y][0] == d]
        base = np.median(rgb[rows[len(rows)*2//3:], x], axis=0)
        if (not runs or runs[-1][-1][0] != x-1 or
                abs(d - runs[-1][-1][1]) > .35 or
                np.linalg.norm(_unit(base) - _unit(runs[-1][-1][3])) > .09 or
                (rows[0] > h//2) != (runs[-1][-1][2][0] > h//2)):
            runs.append([])
        runs[-1].append((x, d, rows, base))

    regions = []
    for run in runs:
        left, right = run[0][0], run[-1][0]
        center = (left + right) / 2
        depth = float(np.mean([r[1] for r in run]))
        height = float(np.mean([len(r[2]) for r in run]))
        coords = [(y, x) for x, _, rows, _ in run for y in rows]
        pixels = rgb[tuple(zip(*coords))]
        upper = np.mean([rgb[rows[:max(1, len(rows)//2)], x].mean(0)
                         for x, _, rows, _ in run], axis=0)
        lower = np.median([r[3] for r in run], axis=0)
        ratio = (upper - lower) / (upper + lower + 1)
        prominence = height / h / (1 + depth)
        # Keep position weak so turning does not change a familiar face.
        features = np.r_[4 * (_unit(lower) - 1/np.sqrt(3)),
                         _unit(pixels.mean(0)), pixels.std(0)/255, ratio,
                         .5 * (run[0][2][0] > h//2),
                         .1 * np.array([height/h, prominence, center/w, len(run)/w])]
        # Masonry has a raised bright seam across the middle.
        mid = h//2
        seam = [rgb[mid, x].mean() / max(1, rgb[[mid-1, mid+1], x].mean())
                for x, _, rows, _ in run if mid-1 in rows and mid+1 in rows]
        blocked = bool(seam and 1.10 < np.median(seam) < 1.4)
        regions.append(dict(features=features, coords=coords, x_center=center,
                            span=len(run), depth=depth, height=height,
                            prominence=prominence, blocked=blocked))
    for r in regions:
        r["occluded"] = r["blocked"] or r["span"] < 2 or r["height"] < 2 or any(
            b["blocked"] and b["depth"] + .35 < r["depth"] and
            abs(b["x_center"] - r["x_center"]) == (b["span"] + r["span"])/2
            for b in regions)
    return regions


def region_ground_truth(frame, region):
    counts = Counter(frame[y][x][2] for y, x in region["coords"])
    return counts.most_common(1)[0][0]


class VisualLearner:
    def __init__(self):
        self.prototypes = {}
        self.counts = {}

    def observe_and_learn(self, frame, min_span=2):
        for r in extract_regions(frame):
            if r["occluded"] or r["span"] < min_span:
                continue
            name = region_ground_truth(frame, r)
            if not name or name == "unknown":
                continue
            n = self.counts.get(name, 0)
            self.prototypes[name] = (self.prototypes.get(name, 0) * n + r["features"]) / (n+1)
            self.counts[name] = n+1

    def recognise(self, frame, threshold=.72, occluded_unknown=True, *, regions=None):
        if regions is None:
            regions = extract_regions(frame)
        result = []
        gallery = {k: _unit(v) for k, v in self.prototypes.items()}
        for r in regions:
            f = _unit(r["features"])
            score, name = max(((float(f @ v), k) for k, v in gallery.items()),
                              default=(0., "unknown"))
            hidden = r["occluded"] or name in scene.BLOCK
            uncertain = score < threshold or name == "unknown"
            if hidden or uncertain:
                name = "unknown"
            result.append(dict(label=name, confidence=0. if hidden else max(0., min(1., score)),
                               x_center=r["x_center"], span=r["span"], depth=r["depth"],
                               occluded=hidden or (occluded_unknown and uncertain)))
        return result

    def to_dict(self):
        return dict(prototypes={k: v.tolist() for k, v in self.prototypes.items()},
                    counts=self.counts.copy())

    @classmethod
    def from_dict(cls, data):
        learner = cls()
        learner.prototypes = {k: np.array(v, float) for k, v in data["prototypes"].items()}
        learner.counts = data["counts"].copy()
        return learner


class VisionStream:
    def __init__(self, learner=None, effort="normal"):
        self.learner = learner or VisualLearner()
        self.effort = effort
        self.previous_rgb = None
        self.tracks = {}
        self._features = {}
        self._next = 1
        self.attention = self._calm()

    @staticmethod
    def _calm():
        return dict(target=None, angle_offset_deg=0., saliency=0., reason="calm")

    def step(self, world, pos, angle, effort=None, learn=False, seed=0):
        self.effort = effort or self.effort
        w, h, stride = EFFORT_MODES[self.effort]
        frame = degrade_frame(scene.view(world, pos, angle, width=w, height=h),
                              *world.conditions[:2], seed=seed)
        rgb = _rgb(frame)
        old = self.previous_rgb
        old_width = w if old is None else old.shape[1]
        delta = np.zeros((h, w))
        if old is not None and old.shape == rgb.shape:
            delta = np.abs(rgb-old).mean(2)/255
        self.previous_rgb = rgb
        motion = float(delta[::stride, ::stride].mean())
        if learn:
            self.learner.observe_and_learn(frame)
        regions = extract_regions(frame)
        seen = self.learner.recognise(frame, regions=regions)
        available = set(self.tracks)
        tracks, features = {}, {}
        self.attention = self._calm()
        for r, sight in zip(regions, seen):
            x, label = r["x_center"], sight["label"]
            f = _unit(r["features"])
            candidates = []
            for i in sorted(available):
                t = self.tracks[i]
                dx = abs(x/w - (t["x_center"] + t["velocity_x"])/old_width)
                similarity = float(f @ self._features[i])
                if dx < .35 and similarity > .8 and label == t["label"]:
                    candidates.append((dx + 1-similarity, i))
            if candidates:
                _, key = min(candidates)
                available.remove(key)
                last = self.tracks[key]
                velocity = x - last["x_center"] * w/old_width
                age = last["age"]+1
            else:
                key = self._next
                self._next += 1
                velocity, age = 0., 1
            tracks[key] = dict(label=label, x_center=x, depth=r["depth"],
                               velocity_x=velocity, age=age, seen_count=age)
            features[key] = f
            if r["occluded"]:
                continue
            change = float(delta[tuple(zip(*r["coords"]))].mean())
            reason = ("motion" if change > .025 else "face" if label in scene.NAMES
                      else "novel" if age == 1 else "calm")
            score = change + r["prominence"] + .4*(label in scene.NAMES)
            if reason != "calm" and score > self.attention["saliency"]:
                self.attention = dict(target=label, angle_offset_deg=80*((x+.5)/w-.5),
                                      saliency=score, reason=reason)
        self.tracks, self._features = tracks, features
        return dict(frame=frame, effort=self.effort, motion=motion, changed=motion > .001,
                    detections=seen, tracks=tracks, attention=self.attention)


def evaluate_vision(seed=0):
    """Score visible non-barrier patches, counting abstentions as misses."""
    world = World(seed=seed)

    def conditions(hour, weather):
        world.hour = hour
        while world.conditions[1] != weather:
            world.hour += 24

    conditions(7, "clear")
    learner = VisualLearner()
    views = [((0, 0), 0), ((0, 2), 0), ((2, 2), 180), ((2, 0), 180),
             ((5, 5), 0), ((6, 5), 0), ((6, 10), 0), ((7, 2), 0)]
    for pos, angle in views:
        learner.observe_and_learn(scene.view(world, pos, angle))

    world.opened.append([3, 2])
    learner.observe_and_learn(scene.view(world, (4, 2), 180))
    world.opened.clear()

    def accuracy(samples):
        hits = []
        for sample in samples:
            frame = sample["frame"]
            for region, found in zip(extract_regions(frame), sample["detections"]):
                truth = region_ground_truth(frame, region)
                if truth and truth not in scene.BLOCK:
                    hits.append(found["label"] == truth)
        return sum(hits)/len(hits) if hits else 0.

    def survey():
        return accuracy(VisionStream(learner).step(world, p, a+offset, seed=seed)
                        for p, a in views for offset in (-13, 17))

    novel = survey()
    stream = VisionStream(learner)
    route = [stream.step(world, (x, 5), 0, seed=seed) for x in (4, 5, 6, 7)]
    moving = accuracy(route)
    # Follow the resident at the centre of the stall across adjacent views.
    ids = [{i for i, t in sample["tracks"].items() if t["label"] == "Jun"}
           for sample in route]
    continuity = sum(bool(a & b) for a, b in zip(ids, ids[1:])) / (len(ids)-1)
    blocked = [learner.recognise(scene.view(world, p, 180))
               for p in ((4, 2), (4, 5))]
    unknown = sum(bool(row) and all(t["label"] == "unknown" for t in row)
                  for row in blocked) / len(blocked)
    count = len(learner.prototypes)
    conditions(23, "clear")
    night = survey()
    conditions(7, "rain")
    return dict(novel_angle_acc=novel, moving_acc=moving, night_acc=night,
                rain_acc=survey(), occlusion_unknown_rate=unknown,
                motion_detected=all(s["changed"] for s in route[1:]),
                track_continuity=continuity, prototypes=count)
