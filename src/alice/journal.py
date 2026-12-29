"""Private, rule-written reflections. No conversation or decoder access."""


from .village import leaks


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
    model = m.self_model
    values = weigh(m)
    first, second = sorted(values, key=values.get, reverse=True)[:2]
    if values[first] - values[second] <= .25:
        model.record_conflict(first, second, first, "weekly reflection", day)
    known = set(m.trust).union(e["name"] for e in m.exchanges)
    known.update(name for ep in m.memory.episodes for name in ep.people)
    for kind, favourite in sorted(m.favourites().items()):
        if kind == "person" and favourite["name"] not in known:
            continue
        model.record_favourite(kind, favourite["name"], day, favourite["score"])
    sources = dict(start=m.clock-7*86400, exchanges=len(m.exchanges),
                   causes=len(m.causes), questions=len(m.questions),
                   favourites=len(model.favourite_history), conflicts=len(model.value_conflicts),
                   attachment=m.drives.attachment.level, rest=m.drives.rest.level)
    feeling = quiet(m.drives.attachment.level, m.drives.rest.level)
    entry = _week(m, day, sources, values, feeling)
    m.journal.append(entry)
    model.narrative.append(entry["story"])
    model.revise_story(m, day)


def _week(m, day, sources, values, feeling):
    def recent(key):
        rows = getattr(m, key)
        if not 0 <= sources[key] <= len(rows):
            raise ValueError(key)
        return [e for e in rows[:sources[key]] if e["time"] > sources["start"]]

    model = m.self_model
    if not 0 <= sources["favourites"] <= len(model.favourite_history):
        raise ValueError("Missing favourites")
    events = recent("exchanges")
    first, second = sorted(values, key=values.get, reverse=True)[:2]
    if values[first] - values[second] <= .25:
        index = sources["conflicts"] - 1
        if index < 0 or model.value_conflicts[index] != dict(
                day=day, values=[first, second], chosen=first, context="weekly reflection"):
            raise ValueError("Missing choice")
    lines = [f"On my own tonight I feel {feeling}."]
    evidence = []
    for act, phrase in (("slip", "I felt guilty about how I spoke to"),
                        ("repair", "I went back to apologise to"),
                        ("kind", "I was grateful for a kind word from")):
        event = next((e for e in events if e["act"] == act), None)
        if event:
            evidence.append(event)
            lines.append(f"{phrase} {event['name']}. I said “{event['line']}”")
    turns = sum(e["action"] == "turn" for e in recent("causes"))
    if turns >= 4:
        lines.append(f"I turned {turns} times. Perhaps I'm practising to be a windmill.")
    questions = recent("questions")
    if questions:
        lines.append(questions[-1]["question"])
    previous = {}
    for row in m.self_model.favourite_history[:sources["favourites"]]:
        kind, name = row["kind"], row["name"]
        old = previous.get(kind)
        if row["day"] == day and old is not None and old != name:
            lines.append(f"My favourite {kind} changed from {old} to {name}.")
        previous[kind] = name
    lines.append(f"I put {first} ahead of {second} tonight.")
    story = " ".join(line for line in lines if not leaks(line))
    return dict(week=day//7, day=day, triggers=[dict(e) for e in evidence],
                weights=values, turns=turns, feeling=feeling, story=story, sources=sources)


def verify_grounding(mind):
    """Replay the recorded clauses so even an added name in free prose is caught."""
    model = mind.self_model
    missing, hits = [], []
    for entry in mind.journal:
        story = entry.get("story", "")
        hits.extend(leaks(story))
        try:
            expected = _week(mind, entry["day"], entry["sources"],
                             entry["weights"], quiet(entry["sources"]["attachment"],
                                                     entry["sources"]["rest"]))
            valid = entry == expected
        except (KeyError, ValueError, TypeError, IndexError):
            valid = False
        if not valid:
            missing.append(story)
    for revision, chapter in enumerate(model.autobiography, 1):
        summary = chapter.get("summary", "")
        hits.extend(leaks(summary))
        try:
            valid = (chapter["revision"] == revision and
                     summary == model._summary(mind, chapter["grounded_sources"]))
        except (KeyError, ValueError, TypeError, IndexError):
            valid = False
        if not valid:
            missing.append(summary)
    return dict(grounded=not (missing or hits), ungrounded_mentions=missing,
                leak_hits=hits, chapters=len(model.autobiography), weeks=len(mind.journal))
