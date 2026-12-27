"""Sleep is the only training boundary."""
import math
import numpy as np
from .model import Config, Model
from .data import corpus, SEED
from .train import train
from .tokenizer import BPE

STAGES = ("infant", "child", "adolescent", "adult")
# Separate probes, never supplied as training examples.
PROBES = ["Alice feels calm.", "Hello Mira, how are you?",
          "I believe I remember a day in the garden."]


def expand(model, extra=32):
    c = model.config
    rng = np.random.default_rng(c.hidden)
    for i in range(c.depth):
        a, b = "a"+str(i), "b"+str(i)
        model.w[a] = np.column_stack((model.w[a], rng.normal(0,.1,(c.width,extra))))
        model.w[b] = np.vstack((model.w[b], np.zeros((extra,c.width))))
    c.hidden += extra


def curriculum(mind, stage, start):
    rows = []
    for i,e in enumerate(mind.memory.episodes[start:], start):
        source = f"episode/{i}"
        if e.source != "experience" and stage == 0:
            continue
        rows.append([source+"/"+e.source, e.text])
        rows.append([source+"/feeling", "Alice felt "+e.feeling+" with "+" ".join(e.people)])
    if stage >= 2:
        rows.extend([["narrative", s] for s in mind.self_model.narrative[-2:]])
        rows.append(["beliefs", "I often recall "+" ".join(mind.memory.beliefs)[:60]])
    if stage >= 3:
        rows.extend([["original", s] for s in SEED])
    return rows


def score(model, rows):
    return sum(model.loss(r) for r in rows)/len(rows)


def rehearse(model, fresh, old, tolerance=.025, replay=True, lr=.0007):
    before = score(model, old)
    checkpoint = model.snapshot()
    mixed = []
    for i,row in enumerate(fresh):
        mixed.append(row)
        if replay:
            mixed.append(old[i%len(old)])
    train(model, mixed, len(mixed), lr=lr)
    delta = score(model, old)-before
    if not math.isfinite(delta) or delta > tolerance:
        return Model.restore(checkpoint), delta, True
    return model, delta, False


def learn(mind, state):
    stage = state.get("stage", 0)
    start = state.get("cursor", 0)
    if start == len(mind.memory.episodes):
        return
    if not state:
        tok = BPE.fit([s for _,s in corpus(mind)])
        model = Model(Config(vocab=len(tok.table)))
        state.update(pairs=tok.pairs, replay=[], stage=0, history=[], milestones=[])
    else:
        tok = BPE(state["pairs"])
        model = Model.restore(state["model"])
    examples = curriculum(mind, stage, start)
    if not examples:
        state["model"] = model.snapshot()
        return

    def encode(rows):
        return [tok.encode(text+"\n")[:model.config.context+1] for _,text in rows if text]

    old = state["replay"] or examples[:8]
    fresh = encode(examples)
    # Track a fixed cohort independently from the rolling replay score.
    state.setdefault("anchor", examples[:8])
    anchor = encode(state["anchor"])
    prior = model.snapshot()
    rate = .0007/(1+len(state["history"]))
    model, delta, rollback = rehearse(model, fresh, encode(old), lr=rate)
    probes = [model.loss(tok.encode(p)) for p in PROBES]
    validation = sum(probes)/len(probes)
    if validation > state.get("best", math.inf)+.10:
        model = Model.restore(prior)
        rollback = True
    if not rollback:
        state["best"] = min(validation, state.get("best", math.inf))
    # Rejected windows are logged and skipped rather than retried indefinitely.
    state["cursor"] = len(mind.memory.episodes)
    if not rollback:
        pool = state["replay"] + examples
        state["replay"] = pool[:8] + pool[8:][-24:]
    probes = [model.loss(tok.encode(p)) for p in PROBES]
    if stage < 3 and not rollback and max(probes[:stage+1]) < [4.8,4.3,3.8][stage]:
        expand(model)
        state["stage"] += 1
        state["milestones"].append([len(state["history"])+1, STAGES[stage+1]])
    retained = score(model, anchor)
    state["anchor_best"] = min(retained, state.get("anchor_best", math.inf))
    state["history"].append(dict(stage=STAGES[state["stage"]], probes=probes,
                                 perplexity=math.exp(model.loss(tok.encode(
                                     "I heard a bell near the workshop."))),
                                 forgetting=retained-state["anchor_best"],
                                 replay_delta=delta, rollback=rollback,
                                 params=model.config.count()))
    state["model"] = model.snapshot()
