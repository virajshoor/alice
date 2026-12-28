"""Sleep is the only training boundary."""
import math
import numpy as np
from ..memory import words
from .model import Config, Model
from ..village import leaks
from .data import SEED, originals
from .train import train
from .tokenizer import BPE

STAGES = ("infant", "child", "adolescent", "adult")
# Separate probes, never supplied as training examples.
PROBES = (
    "Mira feels quiet beside Alice.", "Sol rests under a cedar.",
    "A small cup warms my hands.", "The river reflects pale clouds.",
    "I remember footsteps after rain.", "Who left this flower here?",
    "A bell called us home.", "Alice felt safe with Mira.",
    "Please wait by the bridge.", "My book smells of apples.",
    "We shared a bench at dusk.", "A bird crossed the market.",
    "I feel tired but hopeful.", "Can we rest together?",
    "The shrine door creaked softly.", "Sol carried water uphill.",
    "Our garden sleeps in winter.", "I chose another path today.",
    "The lane was empty again.", "Her name sounds familiar.",
)


def safe(rows):
    return [row for row in rows if row[1] and not leaks(row[1]) and not any(
        probe.casefold() in row[1].casefold() for probe in PROBES)]


def stratify(rows, episodes, limit=32):
    """Round robin across age, high/low salience and provenance."""
    groups = {}
    for row in rows:
        source = row[0].split("/")
        age, high = 0, False
        if source[0] == "episode":
            event = episodes[int(source[1])]
            age = min(2, int((episodes[-1].time-event.time)//(7*86400)))
            high = event.salience >= .5
        groups.setdefault((age, high, source[-1]), []).append(row)
    # Preserve both ends even before examples cross the weekly boundaries.
    def timestamp(row):
        parts = row[0].split("/")
        return episodes[int(parts[1])].time if parts[0] == "episode" else 0

    for bucket in groups.values():
        bucket.sort(key=timestamp)
    oldest = False
    selected = []
    while groups and len(selected) < limit:
        for key in list(groups):
            bucket = groups[key]
            selected.append(bucket.pop(0 if oldest or key[0] == 2 else -1))
            if not bucket:
                del groups[key]
            if len(selected) == limit:
                break
        oldest = not oldest
    return selected


def expand(model, extra=32):
    c = model.config
    rng = np.random.default_rng(c.hidden)
    for i in range(c.depth):
        a, b = "a"+str(i), "b"+str(i)
        model.w[a] = np.column_stack((model.w[a], rng.normal(0,.1,(c.width,extra))))
        model.w[b] = np.vstack((model.w[b], np.zeros((extra,c.width))))
    c.hidden += extra


def grow_tokens(model, tok, rows, count=16):
    """Append merges. Existing token numbers and weights stay intact."""
    new = BPE.fit([line for _, line in safe(rows)], count, tok.pairs)
    w = model.w
    for a, b in new.pairs[len(tok.pairs):]:
        w["embed"] = np.vstack((w["embed"], w["embed"][[a,b]].mean(0)))
        w["out"] = np.column_stack((w["out"], w["out"][:, [a,b]].mean(1)))
    model.config.base_vocab = model.config.base_vocab or model.config.vocab
    model.config.vocab = len(new.table)
    return new


def curriculum(mind, stage, start):
    rows = []
    for i,e in enumerate(mind.memory.episodes[start:], start):
        source = f"episode/{i}"
        if stage == 0:
            names = " ".join(n for n in e.people if n.isalpha())
            rows.append([source+"/comfort", f"Alice felt {e.feeling}. Rest with {names or 'Alice'}."])
            continue
        rows.append([source+"/"+e.source, e.text])
        rows.append([source+"/feeling", "Alice felt "+e.feeling+" with "+" ".join(e.people)])
    if stage >= 1:
        rows.extend(originals())
    if stage >= 2:
        rows.extend([["narrative", s] for s in mind.self_model.narrative[-2:]])
        rows.append(["beliefs", "I often recall "+" ".join(mind.memory.beliefs)[:60]])
    if stage >= 3:
        rows.extend([["original", s] for s in SEED])
    return safe(rows)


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


GATES = ((7, 6, 5.5, .6, .8), (14, 25, 4.6, .8, .9), (28, 60, 3.8, .95, 1.))


def transition(stage, elapsed, vocab, loss, mention, consistency, rollback):
    def passes(index):
        _, size, ceiling, recall, accuracy = GATES[index]
        return (vocab >= size and loss <= ceiling and mention >= recall
                and consistency >= accuracy)
    if stage and not passes(stage-1):
        return stage-1
    if stage < 3 and elapsed >= GATES[stage][0] and passes(stage) and not rollback:
        return stage+1
    return stage


def accepts(best, before, candidate, recent_gain):
    # Spend less of the remaining margin when new experience gains are small.
    return (math.isfinite(candidate) and math.isfinite(recent_gain)
            and recent_gain > 0 and candidate <= best + .08
            and candidate-before <= recent_gain + .002)


def learn(mind, state, day=0):
    stage = state.get("stage", 0)
    start = state.get("cursor", 0)
    if start == len(mind.memory.episodes):
        return
    if not state:
        tok = BPE.fit([s for _,s in curriculum(mind, stage, start)] or ["Alice"], count=8)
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

    old = safe(state["replay"]) or stratify(examples, mind.memory.episodes)
    prior = model.snapshot()
    fixed = BPE(state.setdefault("probe_pairs", tok.pairs.copy()))
    ids = [fixed.encode(p) for p in PROBES]
    before = score(model, ids)
    best = min(state.get("probe_best", math.inf), before)
    window = len(state["history"])
    margin = max(0., best + .08 - before)
    rate = .0007 / (1 + (window/6)**2) * max(.01, min(1., margin/.05))
    known = {text for _, text in old}
    distinct = {text: row for row in examples for text in [row[1]]}
    novel = [row for text, row in distinct.items() if text not in known]
    batch = encode(examples + novel)
    if tok.pairs != fixed.pairs:
        # Keep reading the original alphabet as well as the new merges.
        batch.extend(fixed.encode(text+"\n")[:model.config.context+1]
                     for _, text in examples[::2])
    recent = encode([r for r in examples if r[0].startswith("episode/")
                     and not r[0].endswith("/feeling")][-16:] or examples)
    initial = score(model, recent)
    for attempt in range(3):
        model, delta, rollback = rehearse(Model.restore(prior), batch, encode(old), lr=rate)
        candidate = score(model, ids)
        final = score(model, recent)
        if not rollback and accepts(best, before, candidate, initial-final):
            break
        rollback = True
        if attempt < 2:
            rate /= 8
    if rollback:
        model = Model.restore(prior)
        final = initial
    state["cursor"] = len(mind.memory.episodes)
    # Failed attempts still contribute safe observations to future replay.
    pool = {row[1]: row for row in safe(state["replay"]) + examples}
    state["replay"] = stratify(list(pool.values()), mind.memory.episodes, 40)
    probes = [model.loss(row) for row in ids]
    retained = sum(probes)/len(ids)
    state["probe_best"] = min(best, retained)
    vocabulary = set(state.get("vocabulary", []))
    if not rollback:
        for _, line in examples:
            vocabulary.update(words(line))
    state["vocabulary"] = sorted(vocabulary)
    mentions = [v for _, v in mind.checks if v is not None]
    recall = sum(mentions)/len(mentions) if len(mentions) >= 3 else 0.
    consistency = sum(v for v, _ in mind.checks)/max(1, len(mind.checks))
    new = transition(stage, day-state.get("entered", 0), len(vocabulary),
                     retained, recall, consistency, rollback)
    if new != stage:
        if new > state.get("peak", stage):
            trial = Model.restore(model.snapshot())
            updated = grow_tokens(trial, tok, examples + old)
            losses = [trial.loss(row) for row in ids]
            cost = sum(losses)/len(ids)
            if (accepts(best, before, cost, initial-score(trial, recent))
                    and score(trial, encode(old))-score(Model.restore(prior), encode(old)) <= .025
                    and cost <= GATES[stage][2]):
                model, probes, retained = trial, losses, cost
                final = score(model, recent)
                delta = score(model, encode(old))-score(Model.restore(prior), encode(old))
                state["pairs"] = updated.pairs
                state["probe_best"] = min(best, retained)
            expand(model, 64 if new == 2 else 32)
        state.update(stage=new, entered=day, peak=max(new, state.get("peak", stage)))
        if new < stage:
            state["replay"] = []
        state["milestones"].append([day, STAGES[new]])
    state["history"].append(dict(stage=STAGES[state["stage"]], probes=probes,
                                 perplexity=math.exp(retained), lr=rate,
                                 vocab=len(vocabulary), mention=recall, consistency=consistency,
                                 recent_before=initial, recent_after=final,
                                 novel=len(novel), attempts=attempt+1,
                                 candidate_loss=candidate if math.isfinite(candidate) else None,
                                 forgetting=retained-state["probe_best"],
                                 replay_delta=delta, rollback=rollback,
                                 tokens=model.config.vocab, params=model.config.count()))
    state["model"] = model.snapshot()
