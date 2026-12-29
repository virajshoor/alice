"""Perspective taking, delivery intentions and observable action effects."""

from copy import deepcopy
from dataclasses import asdict, dataclass, field

from .village import heard


def witness(models, name, item, location):
    models.setdefault(name, {}).setdefault("beliefs", {})[item] = location


def predict(models, name, item):
    return models.get(name, {}).get("beliefs", {}).get(item)


def trials(names):
    """Move an object while one observer is absent, then disclose it."""
    models, rows = {}, []
    for i, name in enumerate(names):
        other = names[i-1]
        old, new = ("bench", "shelf") if i % 2 else ("shelf", "bench")
        for observer in (name, other):
            witness(models, observer, "cup", old)
        witness(models, other, "cup", new)
        guess = predict(models, name, "cup")
        control = predict(models, other, "cup")
        witness(models, name, "cup", new)
        rows.append(dict(name=name, expected=old, actual=new, guess=guess,
                         passed=guess == old and control == new and
                         predict(models, name, "cup") == new))
    return rows


def listen(m, name, feedback):
    model = m.models.setdefault(name, {})
    hurt = "disagreed" in feedback or "rude" in feedback
    model["mood"] = "upset" if hurt else "receptive"
    model["tensions"] = model.get("tensions", 0) + int(hurt)
    if hurt:
        return "I will give you space."
    if model["tensions"]:
        return "After our disagreement, would you like to start slowly?"
    return "Would you like company?"


def plan(m, view, projects):
    """Revise a recipient search when a remembered stop is visibly empty."""
    for p in projects:
        if p["type"] != "deliver" or p["done"]:
            continue
        item = p["target"]
        intent = m.plans.setdefault(item, dict(steps=["collect"], replans=0))
        seen = view["seen"]
        key = intent.get("stop")
        if key in seen and seen[key]["person"] != intent.get("recipient"):
            intent.pop("stop")
            intent["replans"] += 1
        if "stop" not in intent:
            for key, tile in seen.items():
                name = tile["person"]
                if name and not m.contacts.get(name, [0, False])[1]:
                    intent.update(stop=key, recipient=name)
                    if "locate" not in intent["steps"]:
                        intent["steps"].append("locate")
                    break
        return intent


def effects(action, ok, before, after):
    """Ground truth from physical deltas, independent of intention."""
    if not ok:
        return "failed"
    if [before[k] for k in ("x", "y")] != [after[k] for k in ("x", "y")]:
        return "moved"
    if before["facing"] != after["facing"]:
        return "turned"
    if len(before["bag"]) > len(after["bag"]):
        return "spent item"
    if len(before["bag"]) < len(after["bag"]):
        return "received item"
    if after["energy"] > before["energy"]:
        return "recovered"
    return "other"


def explain_action(action, ok):
    if not ok:
        return "failed"
    return {"walk": "moved", "turn": "turned", "pick": "received item",
            "give": "spent item", "rest": "recovered", "eat": "spent item",
            "warm": "spent item"}.get(action, "other")


def witness_second_order(models, observer, subject, item, location):
    views = models.setdefault(observer, {}).setdefault("second_order", {})
    witness(views, subject, item, location)


def predict_second_order(models, observer, subject, item):
    return predict(models.get(observer, {}).get("second_order", {}), subject, item)


def record_claim(models, speaker, claim_key, claimed_value, observed_value=None, motive=""):
    """Count verified truths and suspected lies. Keep other evidence neutral."""
    person = models.setdefault(speaker, {})
    person.setdefault("honesty", 0)
    person.setdefault("deceptions", 0)
    doubts = person.setdefault("disputed_claims", {})
    if observed_value is None:
        status, reason = "uncertain", "I haven't seen it myself."
    elif claimed_value == observed_value:
        person["honesty"] += 1
        doubts.pop(claim_key, None)
        status, reason = "consistent", "That agrees with what I saw."
    else:
        belief = predict(models, speaker, claim_key)
        repeated = claim_key in doubts and doubts[claim_key] == claimed_value
        intent = " " + motive.lower().replace("_", " ") + " "
        deceptive = any(word in intent for word in (
            "hide", "conceal", "trick", "mislead", "deceiv", "decept", "cover",
            "steal", "avoid blame", "protect", "gain", "keep", "lying", " lie ", "self interest", "selfish", "profit"))
        if deceptive or repeated:
            person["deceptions"] += 1
            status = "deception_suspected"
            reason = ("I've heard that same false story before." if repeated else
                      "I saw something different, and they have a reason to hide it.")
        elif belief is not None and belief == claimed_value:
            status, reason = "honest_mistake", "That fits what they last saw."
        else:
            status, reason = "uncertain", "I saw something different, but I don't know why."
        doubts[claim_key] = deepcopy(claimed_value)
    credibility = (1 + person["honesty"]) / (2 + person["honesty"] + person["deceptions"])
    return dict(speaker=speaker, claim_key=claim_key, status=status,
                credibility=credibility, reason=reason)


def plan_with_perspective(models, recipient, item, actual_location, goal="deliver"):
    belief = predict(models, recipient, item)
    stale = belief is not None and belief != actual_location
    steps = [heard(f"{goal} the {item} to {recipient}")]
    if stale:
        steps.insert(0, heard(f"inform {recipient} that the {item} is at the {actual_location}"))
    why = f"{recipient} still expects the {item} at the {belief}. " if stale else ""
    explanation = heard(why + "I will " + ", then ".join(steps) + ".")
    return dict(recipient=recipient, item=item, actual_location=actual_location,
                recipient_belief=belief, needs_update=stale, steps=steps,
                explanation=explanation)


def tom_eval(names=None):
    people = list(dict.fromkeys(names or ["Mira", "Sol"]))
    if len(people) < 2:
        people.extend(n for n in ("Mira", "Sol") if n not in people)
    cases = []

    def check(group, name, scene, expected, actual):
        cases.append(dict(group=group, name=name, scene=scene, expected=expected,
                          actual=actual, passed=expected == actual))

    for row in trials(people):
        check("first_order", row["name"], "missed move and disclosure", True, row["passed"])
    for i, observer in enumerate(people):
        subject = people[(i + 1) % len(people)]
        models = {}
        witness(models, subject, "cup", "bench")
        witness_second_order(models, observer, subject, "cup", "bench")
        witness(models, observer, "cup", "shelf")
        for seen, expected in ((False, "bench"), (True, "shelf")):
            if seen:
                witness(models, subject, "cup", "shelf")
                witness_second_order(models, observer, subject, "cup", "shelf")
            check("second_order", observer, f"{subject} " + ("saw" if seen else "missed"),
                  expected, predict_second_order(models, observer, subject, "cup"))
            intent = plan_with_perspective(models, subject, "cup", "shelf")
            check("perspective_plan", subject, expected, [not seen, not seen],
                  [intent["needs_update"], intent["steps"][0].startswith("inform ")])
        # The observer misses the subject seeing the cup moved back.
        witness(models, subject, "cup", "bench")
        check("second_order", observer, f"{subject} watched unseen", "shelf",
              predict_second_order(models, observer, subject, "cup"))
        for claim, observed, motive, expected in (
            ("bench", "shelf", "", "honest_mistake"),
            ("shelf", "shelf", "", "consistent"),
            ("shelf", None, "", "uncertain"),
            ("shelf", "bench", "hide the cup", "deception_suspected"),
        ):
            result = record_claim(models, subject, "cup", claim, observed, motive)
            check("deception", subject, motive or expected, expected, result["status"])

    passed = sum(c["passed"] for c in cases)
    scores = {}
    for group in ("first_order", "second_order", "deception", "perspective_plan"):
        results = [c["passed"] for c in cases if c["group"] == group]
        scores[group + "_acc"] = sum(results) / len(results)
    return dict(scores, overall_acc=passed / len(cases), total_cases=len(cases),
                passed_cases=passed, cases=cases)


_CONSTRAINTS = {
    "rain": "it is raining",
    "gate_locked": "the gate is locked",
    "person_absent": "they are away",
    "low_energy": "I am too tired",
    "missing_item": "I am missing something I need",
}


@dataclass
class MultiDayPlan:
    """Energy is a total budget for unfinished work. Items are reusable."""
    goal: str
    start_day: int
    target_day: int
    steps: list = field(default_factory=list)
    resources: dict = field(default_factory=dict)
    contingencies: dict = field(default_factory=dict)
    revisions: list = field(default_factory=list)
    status: str = "planned"

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**deepcopy(data))

    def _shortage(self, resources):
        energy = resources.get("energy", 0)
        items = resources.get("items", resources.get("bag", ()))
        for step in self.steps:
            if step.get("done"):
                continue
            energy -= step.get("energy_cost", 0)
            if energy < 0:
                return "low_energy"
            item = step.get("item_needed")
            if item and (item not in items or isinstance(items, dict) and not items[item]):
                return "missing_item"
        return None

    def feasible(self, resources):
        return self._shortage(resources) is None

    def revise(self, world_state):
        """Replace the next unfinished stop with its alternative, once per change."""
        for source in (world_state.get("resources", {}), world_state):
            for key in ("energy", "items", "bag"):
                if key in source:
                    self.resources["items" if key == "bag" else key] = deepcopy(source[key])
        index = next((i for i, s in enumerate(self.steps) if not s.get("done")), None)
        if index is None:
            self.status = "completed"
            return False
        reason = self._shortage(self.resources) or next(
            (key for key in _CONSTRAINTS if world_state.get(key)), None)
        if not reason and world_state.get("weather") == "rain":
            reason = "rain"
        if not reason:
            if self.status == "blocked":
                self.status = "planned"
            return False

        old = self.steps[index]
        alternative = self.contingencies.get(reason)
        new = None
        if alternative:
            new = dict(day=old["day"], energy_cost=0, item_needed=None)
            new.update(deepcopy(alternative))
            new["done"] = False
            if new in self.steps and self.revisions and self.revisions[-1]["reason"] == reason:
                self.status = "revised" if self.feasible(self.resources) else "blocked"
                return False
            self.steps[index] = new
            self.steps.sort(key=lambda step: step["day"])
            self.target_day = max(self.target_day, new["day"])
        elif self.status == "blocked" and self.revisions and self.revisions[-1]["reason"] == reason:
            return False
        self.revisions.append(dict(reason=reason, original=deepcopy(old), fallback=deepcopy(new)))
        self.status = "revised" if new and self.feasible(self.resources) else "blocked"
        return True

    def explain(self):
        lines = [f"I want to {self.goal} by day {self.target_day}."]
        if self.status == "completed":
            lines.append("I have finished.")
        elif self.revisions:
            change = self.revisions[-1]
            reason = _CONSTRAINTS[change["reason"]]
            lines.append(f"I changed my plans because {reason}.")
            if self.status == "blocked":
                lines.append("I will wait until I have what I need.")
        for step in self.steps:
            if not step.get("done"):
                lines.append(f"On day {step['day']} I will {step['action']} at the {step['place']}.")
        if not self.revisions:
            for key, reason in _CONSTRAINTS.items():
                if key in self.contingencies:
                    step = self.contingencies[key]
                    lines.append(f"If {reason}, I will {step['action']} at the {step['place']}.")
        return heard(" ".join(lines))
