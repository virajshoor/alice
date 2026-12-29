"""A small word decoder conditioned on one retrieved concept."""
from itertools import chain, islice
from math import cos, pi
from random import Random

import numpy as np

from .model import Model, Config
from .train import train
from ..memory import words
from ..village import origin
from ..world import NAMES, PLACES

FACTS = {
    "name": ("Alice",),
    "feel": "joyful content distressed sad alert sleepy calm".split(),
    "where": [*PLACES.values(), "lane", "bridge", "forest", "open", "moonwell",
              "ford", "Reedwick", "village"],
    "need": "autonomy rest curiosity attachment".split(),
    "remember": [*NAMES, "Viraj", "Naise", "river", "flower", "book", "cup",
                 "apple", "shell", "scroll", "birds", *PLACES.values()],
    "night": [*NAMES, "Viraj", "Naise"],
    "ask": [*NAMES, "Viraj", "Naise"],
    "repair": ["wrong", "disagree", "apologise", "apologize"],
}
PHRASES = {
    "name": ("My name is", "I am"),
    "feel": ("I feel", "Today I feel"),
    "where": ("I am at the", "I can see the"),
    "need": ("I need", "Right now I need"),
    "remember": ("I remember", "I was thinking about"),
    "night": ("Good night ,", "Sleep well ,"),
    "ask": ("How are you ,", "What did you see today ,"),
    "repair": ("I heard you say", "You said"),
}


def examples(kind, value):
    for phrase in PHRASES[kind]:
        if kind == "remember" and value.islower():
            phrase += " the"
        yield [kind, value, ":", *phrase.split(), value, "?" if kind=="ask" else "."]


QUESTIONS = {
    "name": "What is your name", "where": "Where are you",
    "feel": "How do you feel", "need": "What do you need",
    "remember": "What do you remember", "night": "Good night",
    "ask": "How are you", "repair": "What did you say",
}


def _state(m):
    place = m.landmarks[m.route[-1]]["place"] if m.route else "village"
    return dict(name="Alice", where=place, feel=m.affect.label(), need=m.drives.strongest())


def _concept(line):
    tokens = words(line)
    return next((v for v in FACTS["remember"] if v.casefold() in tokens), None)


def _history(m, who=None):
    for turn in reversed(m.dialogue):
        if who and turn["speaker"] != who:
            continue
        topic = _concept(turn["line"])
        if topic:
            yield topic
        fact = turn.get("fact")
        if fact and fact[0] == "remember" and fact[1] in FACTS["remember"]:
            yield fact[1]
    for event in reversed(m.encounters):
        if who and event.get("audio", {}).get("voice") not in (None, who):
            continue
        if topic := _concept(event.get("words", "")):
            yield topic
        for item in event.get("sight", []):
            if item in FACTS["remember"]:
                yield item
    for e in reversed(m.memory.episodes):
        if who and e.source == "dialogue" and who not in e.people:
            continue
        if topic := _concept(e.text):
            yield topic


def _probe_loss(model, probe):
    return sum(model.loss(row) for row in probe) / len(probe)


class Speech:
    def __init__(self, mind):
        self.fact = None
        rng = Random(42)
        rows = [row for kind, values in FACTS.items() for v in values
                for row in examples(kind, v)]
        self.lex = sorted({w for row in rows for w in row} |
                          {w for q in QUESTIONS.values() for w in q.split()})
        self.model = Model(Config(vocab=len(self.lex), width=64, hidden=128,
                                  depth=3, heads=4, context=36), seed=42)
        self.model.w = {k: v.astype(np.float32) for k, v in self.model.w.items()}
        rng.shuffle(rows)
        # Withhold entire utterances, including from lived replay.
        probe = [self.encode(row) for row in rows[:12]]
        corpus = rows[12:]
        prompts = {row[0]: row for row in corpus}
        recent = list(islice(_history(mind), 12))
        corpus += [row for row in corpus if row[0] == "remember" and row[1] in recent]
        # Teach the two missing-context formats without exposing the answer.
        corpus += [[r[0], *context, ":", *r[3:]] for r in prompts.values()
                   for context in ([], QUESTIONS[r[0]].split())]
        corpus = [self.encode(row) for row in corpus]
        epochs = 15
        best = _probe_loss(self.model, probe)
        checkpoint = self.model.w.copy()
        rollbacks = 0
        for epoch in range(epochs):
            rng.shuffle(corpus)
            lr = .0005 + .0005 * (1 + cos(pi * epoch / (epochs - 1)))
            # train mutates weights in place and starts fresh Adam moments.
            self.model.w = {k: v.copy() for k, v in checkpoint.items()}
            train(self.model, corpus, len(corpus), lr=lr)
            loss = _probe_loss(self.model, probe)
            if loss <= best:
                best, checkpoint = loss, self.model.w
            else:
                self.model.w = checkpoint
                rollbacks += 1
        self.metrics = dict(probe_loss=_probe_loss(self.model, probe), best_probe_loss=best,
                            rollbacks=rollbacks, epochs=epochs, vocab_size=len(self.lex),
                            params=self.model.config.count())

    def encode(self, row):
        return [self.lex.index(w) for w in row]

    def decode(self, kind, value, stage, raw=False, blind=False, retrieval=True):
        context = [] if blind else [value] if retrieval else QUESTIONS[kind].split()
        prefix = self.encode([kind, *context, ":"])
        grounded = retrieval and not blind and not raw
        if grounded and stage == 0:
            return {"name": "I'm Alice.", "where": f"In the {value}.",
                    "feel": f"Feel {value}.", "need": f"Need {value}.",
                    "remember": f"Remember {value}.", "night": f"Night, {value}.",
                    "ask": f"Play, {value}?", "repair": f"You said {value}."}[kind]
        candidates = [r[3:] for r in examples(kind, value)] if grounded else []
        out = []
        for _ in range(12):
            logits = self.model.forward(prefix + self.encode(out))[0][-1]
            if grounded and stage == 1:
                allowed = sorted({r[len(out)] for r in candidates if r[:len(out)] == out})
                token = self.lex[max(self.encode(allowed), key=logits.__getitem__)]
            else:
                token = self.lex[int(logits.argmax())]
            out.append(token)
            if token in (".", "?"):
                break
        # Keep the unconstrained draft observable. Repair only the spoken answer.
        if grounded and stage >= 2:
            # Accept novel wording unless it loses or contradicts the fact.
            answers = set(out).intersection(FACTS[kind])
            if answers != {value} or out[-1] != candidates[0][-1] or ":" in out:
                out = candidates[0]
        line = " ".join(out).replace(" ,", ",").replace(" .", ".").replace(" ?", "?")
        if not grounded or stage < 2 or kind in ("night", "ask", "repair"):
            return line
        if kind == "remember" and stage == 3:
            if value in FACTS["ask"]:
                return line + f" How is {value} these days?"
            if value == "book":
                return line + " Which part would you read again?"
            if value == "flower":
                return line + " Do you remember what colour it was?"
        follow = {
            "name": ("What's yours?", "What would you like me to call you?"),
            "feel": ("And you?", "How has your day been so far?"),
            "where": ("Where are you?", "What can you see from where you are?"),
            "need": ("What about you?", "What would help you most today?"),
            "remember": ("Do you remember too?", "What stands out to you about it?"),
        }
        return line + " " + follow[kind][stage - 2]

    def respond(self, m, message, recalled):
        self.fact = None
        if answer := origin(message, m.stage):
            return answer
        tokens = words(message)
        episodes = m.memory.episodes
        who = episodes[-1].people[0] if episodes and episodes[-1].people else "Viraj"
        if who not in FACTS["ask"]:
            who = "Viraj"
        if tokens & {"night", "goodnight"}:
            self.fact = ("night", who)
        elif tokens & {"sorry", "forgive", "apologise", "apologize"}:
            return ("It's all right.", "I forgive you.", "Let's try again, shall we?",
                    "I'm sorry too. Can we start again?")[m.stage]
        elif tokens & {"no", "wrong", "disagree"}:
            return ("Tell me more?", "Why do you disagree?", "I might be wrong. What did I miss?",
                    "I see it differently, but I might be wrong. What do you remember?")[m.stage]
        else:
            if "feeling" in tokens:
                tokens.add("feel")
            for key, value in _state(m).items():
                if key in tokens and value in FACTS[key]:
                    self.fact = (key, value)
                    break
        if self.fact:
            answer = self.decode(*self.fact, m.stage)
            if m.stage == 3 and self.fact[0] != "night" and m.dialogue:
                last = m.dialogue[-1]
                if last["speaker"] == who and last["reply"] == answer:
                    return answer.split(".")[0] + ". Was there something else you meant?"
            return answer

        previous = [t for t in m.dialogue if t["speaker"] == who]
        explicit = _concept(message)
        if explicit:
            past = episodes[:-1] if episodes and episodes[-1].text == message else episodes
            known = any(explicit.casefold() in words(e.text) for e in chain(recalled, reversed(past)))
            if not known and not any(_concept(t["line"]) == explicit for t in previous):
                subject = ("the " if explicit.islower() else "") + explicit
                return (f"More about {explicit}?", f"Tell me about {subject}?",
                        f"What did you notice about {subject}?",
                        f"I'm curious. What caught your eye about {subject}?")[m.stage]
        topic = explicit or next(_history(m, who), None)
        if not topic:
            topic = next((v for e in recalled if (e.source != "dialogue" or who in e.people)
                          and (v := _concept(e.text))), None)
        if explicit or (topic and tokens & {"remember", "it", "that", "more", "again"}):
            self.fact = ("remember", topic)
        elif (m.stage == 3 and topic and
              (len(previous) % 3 == 1 or m.drives.curiosity.level > .7) and
              (not previous or not previous[-1]["reply"].startswith("I've been wondering"))):
            subject = ("the " if topic.islower() else "") + topic
            return f"I've been wondering about {subject}. Could you tell me more?"
        elif m.stage == 3 and not topic and m.drives.curiosity.level > .7:
            return "I've been wondering where the river goes. Shall we find out?"
        elif previous and previous[-1]["reply"].endswith("?"):
            self.fact = ("feel", m.affect.label())
        else:
            self.fact = ("ask", who)
        return self.decode(*self.fact, m.stage)


def _cases(mind):
    cases = _state(mind)
    if topic := next(_history(mind), None):
        cases["remember"] = topic
    return cases


def evaluate_qa(mind):
    """Exact word hit rates on available facts. Only final includes repairs."""
    core = Speech(mind)
    cases = _cases(mind)
    modes = dict(with_retrieval=dict(raw=True), without_retrieval=dict(raw=True, retrieval=False),
                 intent_only=dict(raw=True, blind=True), final={})
    return {mode: sum(v.casefold() in words(core.decode(k, v, mind.stage, **opts))
                      for k, v in cases.items()) / len(cases)
            for mode, opts in modes.items()}


def stage_samples(mind):
    core = Speech(mind)
    cases = _cases(mind)
    return {stage: {k: core.decode(k, v, stage) for k, v in cases.items()}
            for stage in range(4)}
