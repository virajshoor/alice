"""A small word decoder conditioned on one retrieved concept."""
from random import Random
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
}
PHRASES = {
    "name": ("My name is", "I am"),
    "feel": ("I feel", "Today I feel"),
    "where": ("I am at the", "I can see the"),
    "need": ("I need", "Right now I need"),
    "remember": ("I remember", "I was thinking about"),
    "night": ("Good night ,", "Sleep well ,"),
    "ask": ("How are you ,", "What did you see today ,"),
}


def examples(kind, value):
    for phrase in PHRASES[kind]:
        if kind == "remember" and value.islower():
            phrase += " the"
        yield [kind, value, ":", *phrase.split(), value, "?" if kind=="ask" else "."]


class Speech:
    def __init__(self, mind):
        rng = Random(42)
        rows = [row for kind, values in FACTS.items() for v in values
                for row in examples(kind, v)]
        self.lex = sorted({w for row in rows for w in row})
        rng.shuffle(rows)
        self.model = Model(Config(vocab=len(self.lex), width=48, hidden=96,
                                  depth=2, context=24), seed=42)
        corpus = rows*14
        rng.shuffle(corpus)
        for _ in range(40):
            for row in examples("name","Alice"):
                corpus.insert(rng.randrange(len(corpus)), ["name",":",*row[3:]])
        # Replay recent lived concepts, never train on arbitrary speaker prose.
        for e in mind.memory.episodes[-24:]:
            for v in FACTS["remember"]:
                if v.casefold() in words(e.text):
                    corpus.extend(examples("remember", v))
        for turn in mind.dialogue[-12:]:
            if "fact" in turn:
                corpus.extend(examples(*turn["fact"]))
        train(self.model, [self.encode(r) for r in corpus], len(corpus), lr=.0015)

    def encode(self, row):
        return [self.lex.index(w) for w in row]

    def decode(self, kind, value, stage, raw=False, blind=False):
        prefix = self.encode([kind, ":"] if blind or kind == "name" else [kind, value, ":"])
        candidates = [r[3:] for r in examples(kind,value)]
        out = []
        for _ in range(9):
            logits = self.model.forward(prefix+self.encode(out))[0][-1]
            if raw or stage >= 2:
                token = self.lex[int(logits.argmax())]
            else:
                allowed = {r[len(out)] for r in candidates if r[:len(out)] == out}
                token = self.lex[max(self.encode(sorted(allowed)), key=logits.__getitem__)]
            out.append(token)
            if token in (".","?"):
                break
        if not raw and out not in candidates:
            return self.decode(kind,value,0)
        return " ".join(out).replace(" ,",",").replace(" .",".").replace(" ?","?")

    def respond(self, m, message, recalled):
        if answer := origin(message,m.stage):
            return answer
        tokens = words(message)
        who = m.memory.episodes[-1].people[0]
        if "night" in tokens or "goodnight" in tokens:
            self.fact = ("night",who)
            return self.decode(*self.fact,m.stage)
        if "feeling" in tokens:
            tokens.add("feel")
        place = m.landmarks[m.route[-1]]["place"] if m.route else "village"
        facts = {"name":"Alice", "where":place, "feel":m.affect.label(),
                 "need":m.drives.strongest()}
        for key, value in facts.items():
            if key in tokens and value in FACTS[key]:
                self.fact = (key,value)
                break
        else:
            previous = [t for t in m.dialogue if t["speaker"] == who]
            cues = [message]+[t["line"] for t in previous[-1:]]+[e.text for e in recalled]
            topic = next((v for line in cues for v in FACTS["remember"]
                          if v.casefold() in words(line)), None)
            if topic and any(topic.casefold() in words(e.text)
                             for e in m.memory.episodes[:-1]):
                self.fact = ("remember", topic)
            elif previous and previous[-1]["reply"].endswith("?"):
                self.fact = ("feel", facts["feel"])
            else:
                self.fact = ("ask",who)
        return self.decode(*self.fact,m.stage)
