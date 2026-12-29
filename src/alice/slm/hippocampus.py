"""Fast episodic recall and guarded replay into the slow output projection."""
from copy import deepcopy

import numpy as np

from ..memory import words
from ..village import leaks
from .model import Config, Model, softmax
from .tokenizer import BPE


_STOP = words("a an the i my me you your is was are do did at by in on to of and what where how")


class Hippocampus:
    def __init__(self, rank=8, seed=0):
        self.rank = rank
        self.seed = seed
        self.episodes = []

    def record(self, text, place="", people=(), feeling="calm", salience=0.5, day=0):
        people = tuple(people)
        if leaks(" ".join((text, place, feeling, *people))):
            return False
        self.episodes.append(dict(text=text, place=place, people=people,
                                  feeling=feeling, salience=salience, day=day))
        return True

    def retrieve_context(self, query, top_k=3):
        terms = words(query) - _STOP
        today = max((e["day"] for e in self.episodes), default=0)

        def score(e):
            content = " ".join((e["text"], e["place"], e["feeling"], *e["people"]))
            return (2 * len(terms & words(content)) + e["salience"]
                    + .5 / (1 + today - e["day"]))

        return sorted(self.episodes, key=score, reverse=True)[:max(0, top_k)]

    def build_memory_prompt(self, query, top_k=2):
        if leaks(query):
            return "I couldn't make out those words."
        memories = self.retrieve_context(query, top_k)
        return "\n".join([e["text"] for e in memories] + [query])

    def consolidate(self, model, tok, rows, probe_ids, *, steps=24, lr=0.04,
                    scale=0.6, max_probe_delta=0.05):
        limit = model.config.context + 1
        sequences = [tok.encode(row)[:limit] for row in rows]
        multi_probe = bool(probe_ids and isinstance(probe_ids[0], (list, tuple)))
        if not sequences or min(map(len, sequences)) < 2 or not probe_ids:
            raise ValueError("Replay and probe sequences need at least two tokens")
        if not multi_probe and len(probe_ids) < 2:
            raise ValueError("Replay and probe sequences need at least two tokens")
        frozen = [model.forward(ids[:-1])[:2] for ids in sequences]
        base, x = (np.concatenate(parts) for parts in zip(*frozen))
        labels = np.concatenate([ids[1:] for ids in sequences])
        index = np.arange(len(labels)), labels

        def loss(logits):
            return float(-np.log(softmax(logits)[index] + 1e-300).mean())

        def probe_score(m):
            if multi_probe:
                return float(sum(m.loss(p) for p in probe_ids) / len(probe_ids))
            return float(m.loss(probe_ids))

        before = loss(base)
        probe_before = probe_score(model)
        rng = np.random.default_rng(self.seed)
        # A fresh adapter per replay avoids folding previous updates twice.
        A = rng.normal(0, x.shape[1]**-.5, (x.shape[1], self.rank))
        B = np.zeros((self.rank, base.shape[1]))
        moments = [(np.zeros_like(w), np.zeros_like(w)) for w in (A, B)]
        for t in range(1, steps + 1):
            h = x @ A
            g = softmax(base + h @ B)
            g[index] -= 1
            g /= len(labels)
            grads = x.T @ (g @ B.T), h.T @ g
            for w, grad, (m, v) in zip((A, B), grads, moments):
                m *= .9
                m += .1 * grad
                v *= .999
                v += .001 * grad**2
                w -= lr * (m / (1 - .9**t)) / (np.sqrt(v / (1 - .999**t)) + 1e-8)

        candidate = deepcopy(model)
        delta = scale * (A @ B)
        candidate.w["out"] += delta
        after = loss(base + x @ delta)
        probe_after = probe_score(candidate)
        accepted = bool(np.isfinite([before, after, probe_before, probe_after]).all()
                        and after < before and probe_after - probe_before <= max_probe_delta)
        return (candidate if accepted else model), dict(
            accepted=accepted, train_before=before, train_after=after,
            probe_before=probe_before, probe_after=probe_after,
            rank=self.rank, rows=len(sequences))


def unified_lm_eval(seed=0):
    memory = Hippocampus(seed=seed)
    memory.record("I am Alice. I met Mira at the well.", "well", ("Mira",))
    memory.record("I feel calm. I need water.", "well")
    qa = [("What is my name?", "Alice"), ("Where am I?", "well"),
          ("How do I feel?", "calm"), ("What do I need?", "water")]
    scenes = [e["text"] for e in memory.episodes]
    tok = BPE.fit([a for _, a in qa] * 2, count=64)
    rows = scenes + 2 * [q + a for q, a in qa]
    model = Model(Config(vocab=len(tok.table), width=48, hidden=96, depth=2, heads=4), seed)
    probe = tok.encode("I saw the river. Mira is at the gate.")
    updated, report = memory.consolidate(model, tok, rows, probe, steps=36, lr=.016)
    rejected, _ = memory.consolidate(model, tok, ["zzzzzzzz"], probe, max_probe_delta=0.)

    def answers(lm):
        return [tok.decode(lm.generate(tok.encode(q), count=1, temperature=0))
                for q, _ in qa]

    def accuracy(outputs):
        return sum(s == a for s, (_, a) in zip(outputs, qa)) / len(qa)

    outputs = answers(updated)
    return dict(**report, rollback=rejected is model, qa_before=accuracy(answers(model)),
                qa_after=accuracy(outputs), answers=outputs,
                leaks=sum(bool(leaks(s)) for s in scenes + outputs))
