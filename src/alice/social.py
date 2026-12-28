"""Local social encounters. Only spoken outcomes reach Alice."""
PROFILES = {
    "Mira": ("patient", "bud", "plant herbs", "a fox nests by the bridge"),
    "Sol": ("reserved", "lantern", "carve wood", "the old bell is hollow"),
    "Pia": ("curious", "berry", "draw maps", "a spring feeds the garden"),
    "Jun": ("proud", "cup", "brew tea", "the shrine has a twin"),
    "Ivo": ("restless", "apple", "walk", "the river once froze"),
    "Uma": ("quiet", "shell", "weave", "the workshop hides a flute"),
}


def tier(trust):
    return ("guarded" if trust < 0 else "neighbour" if trust < .25 else
            "companion" if trust < .4 else "friend" if trust < .7 else "confidant")


def encounter(world, name, gift=None):
    record = world.residents[name]
    trait, favourite, activity, secret = PROFILES[name]
    for key, default in dict(conflicts=0, repairs=0, tense=False, shared=[],
                             sent=[], told=False, mood=0.).items():
        record.setdefault(key, default)
    record.update(personality=trait, preference=favourite)
    weather = world.conditions[1]
    outcome = []
    if record.get("closed"):
        if gift:
            record["gifts"].append(gift)
            return "received "+gift+" outside, no invitation"
        record["conversations"].append([world.hour, "Alice", "no invitation"])
        return "no invitation"
    if gift:
        record["gifts"].append(gift)
        liked = gift.split("#")[0] == favourite
        gain = .3 if liked else .18
        outcome.append("liked "+gift if liked else "accepted "+gift)
    else:
        talks = record["conversations"]
        if record["tense"]:
            record["tense"] = False
            record["repairs"] += 1
            gain = .14
            outcome.append("we reconciled")
        elif talks and (record["mood"] < -.2 or
                        (trait in ("quiet", "reserved") and weather == "rain") or
                        (trait in ("restless", "proud") and record["gifts"] and
                         record["gifts"][-1].split("#")[0] != favourite
                         and record["conflicts"] < len(record["gifts"]))):
            record["tense"] = True
            record["conflicts"] += 1
            gain = -.23
            outcome.append("we disagreed about "+("visiting in rain" if weather == "rain" else "gifts"))
        else:
            gain = .12 if trait in ("patient", "curious") else .1
            outcome.append("we discussed "+world.season)
            if record["trust"] >= .25:
                record["shared"].append([world.hour, activity])
                outcome.append("we chose to "+activity)
            if record["trust"] >= .4 and not record["sent"]:
                record["sent"].append(name+" keepsake")
                outcome.append("offered a keepsake")
            if record["trust"] >= .7 and not record["told"]:
                record["told"] = True
                outcome.append("confided in me privately")
        talks.append([world.hour, "Alice", "; ".join(outcome)])
    trust = record["trust"]
    if gain > 0:
        gain *= min(1., (1.-trust)/.5)
    record["trust"] = max(-1., trust + gain)
    record["mood"] = .5*record["mood"] + gain - (.18 if weather == "rain" else 0)
    return ", ".join(outcome)
