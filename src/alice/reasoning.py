"""Perspective taking, delivery intentions and observable action effects."""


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
