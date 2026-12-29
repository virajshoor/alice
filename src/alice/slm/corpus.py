"""Deterministic, in-world language examples from Alice's memory."""
from collections import Counter, deque
import re
from unicodedata import normalize

from ..memory import words
from ..village import leaks
from .data import SEED, originals
from .growth import PROBES


def _clean(line):
    return " ".join(normalize("NFKC", line).split())


_HOLDOUT = tuple(_clean(p).casefold() for p in PROBES)
_ACTIONS = {
    "walk": "I walked", "rest": "I rested", "turn": "I turned",
    "open": "I opened the door", "unlock": "I unlocked the gate",
    "pick": "I picked something up", "eat": "I ate", "warm": "I warmed up",
}


def _allowed(line):
    folded = line.casefold()
    return line and not leaks(line) and not any(p in folded for p in _HOLDOUT)


def _filtered(rows):
    for tag, line in rows:
        line = _clean(line)
        if _allowed(line):
            yield [tag, line]


def deduplicate(rows):
    """Keep the earliest attribution for each normalized line."""
    seen = set()
    result = []
    for tag, line in _filtered(rows):
        key = line.casefold()
        if key not in seen:
            seen.add(key)
            result.append([tag, line])
    return result


def balance_by_stage(rows, limit=None):
    """Interleave source families in first-seen order, preserving order within each."""
    groups = {}
    for tag, line in _filtered(rows):
        groups.setdefault(tag.partition("/")[0], deque()).append([tag, line])
    active = deque(groups.values())
    result = []
    while active and (limit is None or len(result) < limit):
        group = active.popleft()
        result.append(group.popleft())
        if group:
            active.append(group)
    return result


def corpus_stats(rows, prior_vocab=None):
    sources = Counter()
    unique, vocab = set(), set()
    for tag, line in _filtered(rows):
        sources[tag.partition("/")[0]] += 1
        unique.add(line.casefold())
        vocab.update(words(line))
    prior = {_clean(word).casefold() for word in prior_vocab or ()}
    return dict(total_lines=sum(sources.values()), unique_lines=len(unique),
                by_source=dict(sources), vocab_size=len(vocab),
                new_vocab_count=len(vocab - prior), vocabulary=sorted(vocab))


def _episode(event, index, stage):
    tag = f"episode/{index}"
    feeling = _clean(event.feeling)
    if feeling and feeling != "unknown":
        if stage:
            yield [tag + "/feeling", f"How do you feel? I feel {feeling}."]
        elif feeling.isalpha():
            yield [tag + "/comfort", f"I feel {feeling}."]
    for name in event.people:
        if name.isalpha() and name != "Alice":
            if stage:
                yield [tag + "/person", f"Who do you remember? I remember {name}."]
            else:
                yield [tag + "/comfort", f"Hello, {name}."]
    text = _clean(event.text)
    if not stage or not _allowed(text):
        return

    # Mind.perceive records place, weather, sound, heard names, then touched items.
    parts = text.split()
    if (event.source == "experience" and len(parts) >= 3
            and parts[1] in ("clear", "rain", "sunless")
            and parts[2] in ("bell", "birds", "wind")):
        place, weather, sound = parts[:3]
        sky = {"clear": "It was clear", "rain": "It was raining",
               "sunless": "The sky was grey"}[weather]
        noise = {"bell": "a bell", "birds": "birds", "wind": "the wind"}[sound]
        yield [tag + "/experience", f"{sky} at the {place}. I heard {noise}."]
        yield [tag + "/place", f"Where are you? I am at the {place}."]
        items = [part for part in parts[3:] if part not in event.people]
    else:
        items = re.findall(r"\b(\w+)#\w+", text)
        text = re.sub(r"(?<=\w)#\w+", "", text)
        if text.startswith("failed "):
            text = "I failed to " + text[7:]
        elif not event.people and text in _ACTIONS:
            text = _ACTIONS[text]
        if text[-1] not in ".!?":
            text += "."
        yield [tag + "/" + event.source, text[0].upper() + text[1:]]
    for item in items:
        thing = item.partition("#")[0]
        if thing:
            yield [tag + "/item", f"What did you notice? I noticed the {thing}."]


def build_corpus(mind, stage, start=0, include_history=True):
    """Select episodes from start onward. History includes unindexed logs and route."""
    rows = []
    for i, event in enumerate(mind.memory.episodes[start:], start):
        rows.extend(_episode(event, i, stage))
    if stage == 0:
        rows.extend([["comfort", "I am Alice."], ["comfort", "Time to rest."],
                     ["comfort", f"I feel {mind.affect.label()}."]])
        return deduplicate(rows)

    rows.extend([["qa/name", "What is your name? I am Alice."],
                 ["qa/need", f"What do you need most? I need {mind.drives.strongest()}."],
                 ["qa/feeling", f"How do you feel? I feel {mind.affect.label()}."]])
    if include_history:
        for key in dict.fromkeys(mind.route):
            place = mind.landmarks.get(key, {}).get("place")
            if place:
                rows.append(["qa/place", f"Where are you? I am at the {place}."])
        for turn in mind.dialogue:
            rows.append(["dialogue", " ".join((turn.get("line", ""), turn.get("reply", "")))])
        rows.extend(["cause", c["line"]] for c in mind.causes)
        if stage >= 2:
            rows.append(["dream", mind.dream])
            rows.extend(["journal", j["story"]] for j in mind.journal)
            rows.extend(["question", q["question"]] for q in mind.questions)
            for turn in mind.exchanges:
                pair = " ".join(p for p in (turn.get("line", ""), turn.get("reply", "")) if p)
                if pair:
                    rows.append(["exchange", pair])
                if stage >= 3 and turn.get("guidance"):
                    rows.append(["exchange/guidance", turn["guidance"]])
            stories = mind.self_model.narrative
            rows.extend(["narrative", s] for s in (stories if stage >= 3 else stories[-2:]))
    rows.extend(originals())
    if stage >= 3:
        rows.extend(["original/seed", line] for line in SEED)
    return deduplicate(rows)
