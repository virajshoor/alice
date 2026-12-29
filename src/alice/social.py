"""Local social encounters. Only spoken outcomes reach Alice."""
from .village import heard, leaks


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
    if record.get("absent"):
        return name+" is away."
    weather = world.conditions[1]
    outcome = []
    if gift:
        gift = heard(gift)
    if record.get("closed"):
        if gift:
            record["gifts"].append(gift)
            return "received "+gift+" outside, no invitation"
        record["conversations"].append([world.hour, "Alice", "no invitation"])
        return "no invitation"
    if gift:
        record["gifts"].append(gift)
        meaning = gift_meaning(name, gift)
        liked = meaning["liked"]
        gain = meaning["resonance"]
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
            if can_confide(world, name) and not record["told"]:
                record["told"] = True
                outcome.append("confided in me privately")
        talks.append([world.hour, "Alice", "; ".join(outcome)])
    gain = _adjust(record, gain)
    record["mood"] = .5*record["mood"] + gain - (.18 if weather == "rain" else 0)
    return ", ".join(outcome)


def _adjust(record, gain):
    trust = record["trust"]
    if gain > 0:
        gain *= min(1., 2 * max(0., 1 - trust)) ** 2
    record["trust"] = max(-1., trust + gain)
    return record["trust"] - trust


def trust_tier_info(trust):
    """Headroom is the distance to the next threshold, or to full trust."""
    for threshold in (0., .25, .4, .7):
        if trust < threshold:
            return dict(tier=tier(trust), next_tier=tier(threshold), headroom=threshold-trust)
    return dict(tier=tier(trust), next_tier=None, headroom=max(0., 1-trust))


# Favourite gift, reply to an apology, and a memory of time together.
_VOICES = {
    "Mira": ("This bud will fill a whole bed of herbs.", "Give it time, like a seed.",
             "the way Mira pats the soil around each stem"),
    "Sol": ("A warm lantern to carve by.", "Thank you. Sit by the lamp a while.",
            "the soft scrape of Sol's knife on wood"),
    "Pia": ("These berries make fine ink for my maps!", "Can we talk about what went astray?",
            "Pia drawing a bend in the river with berry ink"),
    "Jun": ("A cup worthy of my best tea.", "I appreciate a plain apology. I'll put the kettle on.",
            "Jun warming the cups before pouring tea"),
    "Ivo": ("An apple for the long trail!", "Walk with me. We can talk on the way.",
            "Ivo racing ahead to see the next hill"),
    "Uma": ("I'll weave the colours of this sea shell into a shawl.", "I hear you. Stay a little.",
            "the rhythm of Uma's shuttle"),
}


_RESONANCE = {"Mira": .30, "Sol": .28, "Pia": .31, "Jun": .30, "Ivo": .29, "Uma": .27}


def gift_meaning(name, item):
    _, favourite, activity, _ = PROFILES[name]
    liked = item.partition("#")[0] == favourite
    meaning = _VOICES[name][0] if liked else f"I'll set it aside while I {activity}."
    return dict(liked=liked, meaning=meaning, resonance=_RESONANCE[name] if liked else .18)


def can_confide(world, name):
    r = world.residents[name]
    return r["trust"] >= .7 and not any(r.get(k) for k in ("tense", "closed", "absent"))


def _remember(world, name, note):
    world.residents[name].setdefault("notes", []).append([world.hour, note])
    return note


def share_secret(world, holder, listener, subject):
    r = world.residents[holder]
    if (not r.get("told") or listener == holder or listener not in world.residents
            or world.residents[listener].get("absent")):
        return "I said nothing."
    r["betrayals"] = r.get("betrayals", 0) + 1
    r["tense"] = True
    _adjust(r, -.4)
    _remember(world, listener, f"Alice told me about {heard(subject)}.")
    return _remember(world, holder, f"I broke {holder}'s confidence by telling {listener}.")


def keep_secret(world, holder):
    r = world.residents[holder]
    if not r.get("told") or r.get("betrayals"):
        return "There is no confidence left to keep."
    r["secrets_kept"] = r.get("secrets_kept", 0) + 1
    _adjust(r, .035)
    return _remember(world, holder, f"What {holder} told me stays between us.")


def apologise(world, name, note=""):
    r = world.residents[name]
    if r.get("absent") or r.get("closed"):
        return "I'll wait until we can speak."
    r["tense"] = False
    r["repairs"] = r.get("repairs", 0) + 1
    hurt = r.get("conflicts", 0) + r.get("betrayals", 0)
    _adjust(r, .09 / max(1, hurt))
    reply = _VOICES[name][1]
    if hurt > 1:
        reply += " I still need time."
    r.setdefault("repair_log", []).append([world.hour, heard(note), reply])
    return reply


def mark_absent(world, name, reason="away beyond the river"):
    r = world.residents[name]
    if not r.get("absent"):
        r.update(absent=True, absent_since=world.hour, absence_reason=heard(reason))
    return _remember(world, name, f"{name} is away. " + r["absence_reason"])


def feel_absence(world, name, hours_away):
    closeness = {"guarded": .1, "neighbour": .25, "companion": .5,
                 "friend": .75, "confidant": 1.}
    hours = max(0, hours_away)
    intensity = closeness[tier(world.residents[name]["trust"])] * hours / (hours + 24)
    opening = "I miss " if intensity >= .3 else "I remember "
    return dict(intensity=intensity, note=opening + _VOICES[name][2] + ".")


def return_resident(world, name):
    r = world.residents[name]
    if not r.get("absent"):
        return f"{name} is here."
    r["absent"] = False
    r.pop("absent_since")
    r.pop("absence_reason")
    _adjust(r, .04)
    return _remember(world, name, f"I'm glad {name} is back. I missed {_VOICES[name][2]}.")


def relationship_eval(seed=0):
    from copy import deepcopy
    from .world import World

    world = World(seed=seed)
    names = list(PROFILES)
    results = {}
    for i, name in enumerate(names):
        while world.conditions[1] == "rain":
            world.hour += 1
        r = world.residents[name]
        gift = PROFILES[name][1]
        replies, path = [], []

        def record(reply):
            replies.append(reply)
            path.append(r["trust"])

        record(encounter(world, name))
        record(encounter(world, name, gift))
        r["mood"] = -.3
        record(encounter(world, name))
        record(apologise(world, name))
        for _ in range(3):
            record(encounter(world, name, gift))
        record(encounter(world, name))
        alternate = deepcopy(world)
        listener = names[(i+1) % len(names)]
        broken = share_secret(alternate, name, listener, PROFILES[name][3])
        lost = alternate.residents[name]["trust"]
        record(keep_secret(world, name))
        record(mark_absent(world, name))
        hours = 12 * (i+1)
        memory = feel_absence(world, name, hours)
        world.hour += hours
        record(return_resident(world, name))
        results[name] = dict(gift=gift_meaning(name, gift), replies=replies,
                             trajectory=path, shared_trust=lost, breach=broken, memory=memory,
                             conflicts=r["conflicts"], repairs=r["repairs"], told=r["told"])
    return dict(residents=results, max_trust=max(max(v["trajectory"]) for v in results.values()),
                distinct_profiles=len(set(PROFILES.values())),
                distinct_responses=len({v["replies"][3] for v in results.values()}),
                distinct_trajectories=len({tuple(v["trajectory"]) for v in results.values()}),
                leaks=leaks(str(results)))
