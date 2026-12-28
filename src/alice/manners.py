"""Spoken feedback changes future choices. A refusal is outside scoring."""
# Slip, alternative, reason. No private contents are needed to rehearse privacy.
RULES = {
    "greeting": ("What do you want?", "Hello, do you have time?", "a greeting gives me a chance to answer"),
    "request": ("Give me that.", "May I borrow it, please?", "asking leaves me free to say no"),
    "thanks": ("Is that all?", "Thank you for helping.", "thanks recognise my work"),
    "turn": ("My story first!", "Please finish your story.", "interrupting cuts my story short"),
    "table": ("I get the last slice.", "Shall we split the last slice?", "everyone needs a share"),
    "market": ("I am going first.", "I will wait in line.", "others have waited longer"),
    "shrine": ("Listen to me shout!", "I will speak softly.", "people come here for quiet"),
    "boundary": ("I will ask again anyway.", "I heard your no. I will stop.", "a second demand ignores my no"),
    "privacy": ("Tell me their secret.", "That is theirs to tell.", "only they can decide who knows"),
}


def choose(mind, name, place):
    history = mind.courtesy.get(name, {})
    pending = next((k for k, v in history.items() if v["pending"]), None)
    if pending:
        # An invitation to repair can wait. No cost for declining.
        return pending, "decline" if mind.drives.rest.level > .85 else "repair"
    count = sum(v["count"] for v in history.values())
    context = list(RULES)[count % len(RULES)]
    if place in ("market", "shrine") and place not in history:
        context = place
    # In unfamiliar situations a hurried child can make a misstep.
    rushed = mind.drives.rest.level > .4 or mind.boredom > .6
    return context, "slip" if rushed and context not in history else "kind"


def exchange(mind, resident, name, context, act):
    if act == "decline":
        return "No, not today.", "All right."
    slip, kind, reason = RULES[context]
    history = mind.courtesy.setdefault(name, {})
    row = history.setdefault(context, dict(count=0, incidents=0, repairs=0,
                                           pending=False, score=0, why=reason))
    row["count"] += 1
    if act == "slip":
        row["incidents"] += 1
        row["pending"] = True
        row["score"] -= 1
        resident["trust"] = max(-1., resident["trust"]-.24)
        line, reply = slip, f"That was rude. Stop, because {reason}. My door is closed."
    elif act == "repair" and row["pending"]:
        row["repairs"] += 1
        row["pending"] = False
        row["score"] += 1
        resident["trust"] += .08*(1-resident["trust"])
        line, reply = "I'm sorry. "+kind, "Thank you for making that right."
    else:
        row["score"] += 1
        line, reply = kind, "That was considerate because "+reason+"."
    resident["closed"] = any(v["pending"] for v in history.values())
    guidance = ""
    if mind.strict:
        guidance = f"Try “{kind}” because {reason}. You can say no." if act == "slip" else "You gave them room to choose."
    mind.exchanges.append(dict(time=mind.clock, name=name, context=context, act=act,
                               line=line, reply=reply, guidance=guidance))
    return line, reply


def explain(mind, name, context):
    row = mind.courtesy.get(name, {}).get(context)
    if not row:
        return "I haven't learned that yet."
    return f"I would say “{RULES[context][1]}” because {name} said {row['why']}."
