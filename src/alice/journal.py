"""Private, rule-written reflections. No conversation or decoder access."""


def weigh(m):
    return {"curiosity": m.drives.curiosity.level + .2*m.boredom,
            "kindness": m.drives.attachment.level + .25*any(
                v["pending"] for history in m.courtesy.values() for v in history.values()),
            "freedom of mind": m.drives.rest.level + .2*m.drives.autonomy.level}


def quiet(attachment, rest):
    return "lonely" if attachment > max(.55, rest) else "content in solitude"


def reflect_week(m, day):
    week = day//7
    if not week or (m.journal and m.journal[-1]["week"] >= week):
        return
    start = m.clock-7*86400
    events = [e for e in m.exchanges if e["time"] > start]
    values = weigh(m)
    first, second = sorted(values, key=values.get, reverse=True)[:2]
    feeling = quiet(m.drives.attachment.level, m.drives.rest.level)
    lines = [f"On my own tonight I feel {feeling}."]
    evidence = []
    for act, phrase in (("slip", "I felt guilty about how I spoke to"),
                        ("repair", "I went back to apologise to"),
                        ("kind", "I was grateful for a kind word from")):
        event = next((e for e in events if e["act"] == act), None)
        if event:
            evidence.append(event)
            lines.append(f"{phrase} {event['name']}. I said “{event['line']}”")
    turns = sum(e["action"] == "turn" for e in m.causes if e["time"] > start)
    if turns >= 4:
        lines.append(f"I turned {turns} times. Perhaps I'm practising to be a windmill.")
    if m.questions and m.questions[-1]["time"] > start:
        lines.append(m.questions[-1]["question"])
    lines.append(f"I put {first} ahead of {second} tonight.")
    story = " ".join(lines)
    m.journal.append(dict(week=week, day=day, triggers=evidence, weights=values,
                          turns=turns, feeling=feeling, story=story))
    m.self_model.narrative.append(story)
