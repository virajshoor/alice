"""Online predictions from Alice's own experiences."""
from collections import deque
from copy import deepcopy
import json
from random import Random

from .village import leaks


def _key(*parts):
    return json.dumps(parts, ensure_ascii=False)


def _fields(delta):
    return delta if isinstance(delta, dict) else {"": delta}


class _Learner:
    def __init__(self):
        self._contexts = {}
        self._errors = deque(maxlen=1024)

    def _predict(self, key):
        row = self._contexts.get(key)
        if not row:
            return None, 0.0, 0.0, 0
        counts = row["counts"]
        label = max(counts, key=counts.get)
        n = row["n"]
        # Reserve one observation's worth of probability for the unknown.
        return label, deepcopy(row["mean"]), counts[label] / (n + 1), n

    def _learn(self, key, label, delta):
        expected, mean, _, n = self._predict(key)
        old, new = _fields(mean) if n else {}, _fields(delta)
        names = old.keys() | new.keys()
        changes = {k: new.get(k, 0) - old.get(k, 0) for k in sorted(names)}
        distance = sum(abs(v) for v in changes.values())
        error = 1.0 if not n else (float(label != expected) + distance / (1 + distance)) / 2
        surprise = sum(changes.values())
        updated = {k: old.get(k, 0) + v / (n + 1) for k, v in changes.items()}
        row = self._contexts.setdefault(key, {"counts": {}, "first": error, "gain": 0.0})
        counts = row["counts"]
        counts[label] = counts.get(label, 0) + 1
        row.update(n=n + 1, last=error, mean=updated if isinstance(delta, dict) else updated[""])
        row["gain"] += max(0, surprise)
        self._errors.append(error)
        return {"error": error, "surprise": surprise}

    def to_dict(self):
        return {"contexts": deepcopy(self._contexts), "errors": list(self._errors)}

    @classmethod
    def from_dict(cls, data):
        obj = cls()
        obj._contexts = deepcopy(data.get("contexts", {}))
        obj._errors.extend(data.get("errors", []))
        return obj


def _world(action, place, weather, energy):
    return _key(action, place, weather, int(energy // 5))


class WorldPredictor(_Learner):
    def predict(self, action, place, weather="clear", energy=10):
        outcome, delta, confidence, visits = self._predict(_world(action, place, weather, energy))
        return dict(expected_outcome=outcome, expected_delta=delta, confidence=confidence,
                    visits=visits, uncertainty=1 - confidence)

    def observe(self, action, place, outcome, body_delta, weather="clear", energy=10):
        predicted = self.predict(action, place, weather, energy)
        result = self._learn(_world(action, place, weather, energy), outcome, body_delta)
        return dict(result, predicted=predicted, actual=dict(outcome=outcome, body_delta=body_delta))

    def mean_error(self, window=20):
        recent = list(self._errors)[-window:] if window > 0 else []
        return sum(recent) / len(recent) if recent else 0.0


def _social(resident, act, mood, item):
    return _key(resident, act, -1 if mood < -0.25 else 1 if mood > 0.25 else 0, item)


class SocialPredictor(_Learner):
    def predict(self, resident, act, mood=0.0, item=""):
        label, delta, confidence, _ = self._predict(_social(resident, act, mood, item))
        return dict(expected_class=label, expected_trust_delta=delta,
                    confidence=confidence, uncertainty=1 - confidence)

    def observe(self, resident, act, response_class, trust_delta, mood=0.0, item=""):
        return self._learn(_social(resident, act, mood, item), response_class, trust_delta)


class EpistemicCuriosity:
    """Candidates are dictionaries with world or social prediction arguments."""

    def score_options(self, world_pred, social_pred, candidates):
        ranked = []
        for option in candidates:
            if "resident" in option:
                key = _social(option["resident"], option.get("act", option.get("action")),
                              option.get("mood", 0.0), option.get("item", ""))
                learner = social_pred
            else:
                key = _world(option["action"], option["place"], option.get("weather", "clear"),
                             option.get("energy", 10))
                learner = world_pred
            _, _, confidence, visits = learner._predict(key)
            novelty = 1 / (1 + visits) ** 0.5
            ranked.append(dict(option, score=(1 - confidence) * novelty))
        return sorted(ranked, key=lambda option: option["score"], reverse=True)

    def choose_goal(self, world_pred, social_pred, candidates):
        ranked = self.score_options(world_pred, social_pred, candidates)
        if not ranked:
            return None
        goal = ranked[0]
        goal["reason"] = ("I wonder how they feel about it." if "resident" in goal
                          else "I wonder what I'll find there.")
        return goal

    def revise_preferences(self, world_pred, social_pred, current_prefs):
        """Return action and resident weights adjusted by rewarding learning progress."""
        prefs = dict(current_prefs)
        for learner in (world_pred, social_pred):
            for key, row in learner._contexts.items():
                name = json.loads(key)[0]
                progress = max(0, row["first"] - row["last"])
                bonus = progress * row["gain"] / (1 + row["gain"])
                if bonus:
                    prefs[name] = prefs.get(name, 0.0) + bonus
        return prefs


def unscripted_eval(seed=0):
    rng = Random(seed)
    world, social, curiosity = WorldPredictor(), SocialPredictor(), EpistemicCuriosity()
    familiar = dict(action="rest", place="grove")
    for _ in range(5):
        world.observe(**familiar, outcome="refreshed", body_delta=2)
    early = world.mean_error(5)
    for _ in range(20):
        world.observe(**familiar, outcome="refreshed", body_delta=2)
    late = world.mean_error()
    novel = dict(action="walk", place="brook")
    goal = curiosity.choose_goal(world, social, [familiar, novel])
    remark = "fine, whatever"
    lines = [goal["reason"], remark]

    def adapt(first, alternative, response, delta):
        options = [first, alternative] if delta < 0 else [alternative, first]
        def trust(option):
            return social.predict(**option)["expected_trust_delta"]

        before = max(options, key=trust)
        social.observe(**first, response_class=response, trust_delta=delta)
        after = max(options, key=trust)
        lines.append(curiosity.choose_goal(world, social, options)["reason"])
        prediction = social.predict(**first)
        return (before is options[0] and after is options[1]
                and prediction["expected_class"] == response
                and prediction["expected_trust_delta"] == delta)

    person = rng.choice(["Mira", "Nell"])
    gift = dict(resident=person, act="give", item=rng.choice(["pear", "flower"]), mood=-0.7)
    social.observe(person, "give", "happy", 1, mood=0.8, item=gift["item"])
    unseen = adapt(gift, dict(resident=person, act="listen"), "declined", -1)
    social.observe(person, "argue", "hurt", -2)
    for _ in range(3):
        social.observe("Sol", "wave", "friendly", 0.1)
    sorry = dict(resident=person, act="apologize", mood=-0.7)
    apology = (social.predict(person, "argue")["expected_class"] == "hurt"
               and adapt(sorry, dict(resident=person, act="wait"), "forgiven", 1))
    ambiguous = adapt(dict(resident="Sol", act="ask"), dict(resident="Sol", act="clarify"),
                      remark, -0.1)
    return dict(world_error_early=early, world_error_late=late, error_reduced=late < early,
                unseen_social_adapted=unseen, delayed_apology_handled=apology,
                ambiguous_handled=ambiguous, curiosity_chose_novel=goal["place"] == novel["place"],
                leak_hits=sum(len(leaks(line)) for line in lines))
