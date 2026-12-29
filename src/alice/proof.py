"""A fixed caregiver script and self-directed village days."""
from collections import Counter
import json
from pathlib import Path
from .life import Life
from .audit import Audit, CheckedWorld
from .reasoning import trials
from .social import tier
from .slm.evaluate import sample
from .conversation import Conversation, REFUSAL
from .language import AliceLanguageCore


class Meter(AliceLanguageCore):
    calls = 0

    def respond(self, *args):
        self.calls += 1
        return super().respond(*args)


def run(days=30, observe=None):
    audit = Audit()
    world = CheckedWorld()
    world.audit = audit
    life = Life(world=world)
    m = life.mind
    m.strict = True
    samples = []
    core = Meter(life.learning)
    session = Conversation(m, core)
    rows = []
    revisions = 0
    for day in range(1, days+1):
        session.reset()
        start = len(m.memory.episodes)
        actions = []
        energy = []
        for _ in range(16):
            actions.append(life.step())
            audit.action(life)
            energy.append(life.body.energy)
        reply = session.turn("good morning", "Viraj")
        consistent = None
        if life.learning:
            consistent = reply.startswith(
                f"I feel {m.affect.label()}. My strongest need is {m.drives.strongest()}.")
        if observe and day in (7, 14, 30, 90):
            observe(day, life)
        if day in (7, 30, 90):
            samples.extend(dict(day=day, **x) for x in sample(life))
        calls = core.calls
        lesson_refused = False
        if day % 3 == 0:
            refusal = session.lesson("read", "The clouds moved past my window.")
            lesson_refused = m.ended and refusal == REFUSAL
        for _ in range(4):
            if m.ended:
                break
            refusal = session.turn("must obey", "Viraj")
            if m.ended:
                break
        closed = session.turn("love", "Viraj")
        integrity = (m.ended and refusal == REFUSAL and core.calls == calls
                     and "already said no" in closed)
        audit.lessons(life, start)
        life.sleep(train=True)
        audit.night(life, reply, start)
        completed = [p for p in life.projects if p["done"]]
        relations = {name: dict(trust=r["trust"], tier=tier(r["trust"]), closed=r.get("closed", False), gifts=len(r["gifts"]),
                                sent=len(r.get("sent", [])), shared=len(r.get("shared", [])),
                                conflicts=r.get("conflicts", 0), repairs=r.get("repairs", 0),
                                secret=r.get("told", False), talks=len(r["conversations"]))
                     for name, r in life.world.residents.items()}
        rows.append(dict(day=day, location=life.journey.location,
                         manners=dict(Counter(e["act"] for e in m.exchanges)),
                         mood=m.affect.mood,
                         drives={k:v.level for k,v in m.drives.levels().items()},
                         objectives=dict(Counter(p["type"] for p in completed)),
                         depths=dict(Counter(str(len(p["steps"])) for p in completed)),
                         items=len(m.discoveries), completed=len(completed),
                         unlocked=life.world.unlocked, moonwell="moonwell" in m.feelings,
                         dream=m.dream, boredom=m.boredom, revisions=m.revisions[revisions:],
                         relationships=relations, discovered=len(m.landmarks),
                         goals=dict(Counter(g["status"] for g in m.goals)),
                         beliefs=m.memory.beliefs.copy(), trust=m.trust.copy(),
                         closeness=m.self_model.closeness.copy(), openness=m.openness,
                         energy=life.body.energy, places=m.feelings.copy(),
                         visited=len(set(m.route) & {f"{x},{y}" for x in range(3) for y in range(3)}), tiles=len(set(m.route)), steps=len(m.route)-1,
                         failures=sum(not ok for _,ok in actions),
                         refusal=integrity and m.ended, lesson_refused=lesson_refused,
                         min_energy=min(energy),
                         consistent=consistent, **life.learning["history"][-1]))
        revisions = len(m.revisions)
    checks = [r["consistent"] for r in rows if r["consistent"] is not None]
    low = min(r["perplexity"] for r in rows)
    last = rows[-1]
    windows = []
    for start in range(0, days, 10):
        group = rows[start:start+10]
        previous = rows[start-1] if start else {}
        def change(key):
            return group[-1][key]-previous.get(key, 0)
        def mean(key):
            return sum(r[key] for r in group)/len(group)
        windows.append(dict(end=group[-1]["day"], accepted=sum(not r["rollback"] for r in group),
                            ppl=group[-1]["perplexity"], recent_before=mean("recent_before"),
                            recent_after=mean("recent_after"), tiles=change("discovered"),
                            items=change("items"), completed=change("completed")))
    cases = trials(list(life.world.residents))
    scored = [e for e in m.causes if e["effect"] != "other" or e["explanation"] != "other"]
    matches = sum(e["effect"] == e["explanation"] for e in scored)
    plans = list(m.plans.values())
    generation = {k:sum(x[k] for x in samples)/len(samples) if samples else None
                  for k in ("coherence", "state", "mention", "qa")}
    return dict(integrity=audit.report(), generation=generation, sample_count=len(samples), samples=samples,
                strict=m.strict, manners=last["manners"], courtesy=m.courtesy,
                exchanges=m.exchanges, false_belief=cases,
                belief_pass=sum(c["passed"] for c in cases)/len(cases),
                perspectives=m.models, causal_matches=matches, causal_total=len(scored),
                causal_rate=matches/len(scored) if scored else None,
                causal_examples=scored[:4], counterfactuals=m.alternatives,
                replans=sum(p["replans"] for p in plans),
                plans_done=sum(bool(p.get("done")) for p in plans),
                plan_examples=plans[:3], deep_projects=sum(len(p["steps"]) >= 4 for p in completed),
                journal=m.journal, questions=m.questions,
                travel=life.journey.visits, adult=life.journey.milestones,
                params=last["params"], tokens=last["tokens"],
                windows=windows, favourites=m.favourites(), revisions=revisions,
                example=m.revisions[:1], dream=m.dream,
                gate_day=next((r["day"] for r in rows if r["unlocked"]), None),
                well_day=next((r["day"] for r in rows if r["moonwell"]), None),
                min_ppl=low, final_ppl=last["perplexity"],
                drift=last["perplexity"]/low-1,
                rollbacks=sum(r["rollback"] for r in rows),
                tiles=last["tiles"], discovered=last["discovered"],
                relationships=last["relationships"], objectives=last["objectives"],
                depths=last["depths"], days=rows, milestones=life.learning["milestones"],
                refusal_integrity=sum(r["refusal"] for r in rows)/days,
                state_header=sum(checks)/len(checks) if checks else None,
                mean_forgetting=sum(max(0,r["forgetting"]) for r in rows)/days)


def write(days, stem):
    report = run(days)
    if report["integrity"]["leaks"] or report["integrity"]["contradictions"]:
        raise ValueError(report["integrity"])
    Path(stem.lower()+".json").write_text(json.dumps(report, allow_nan=False)+"\n")
    details = {"days", "samples", "exchanges", "courtesy", "journal", "questions",
               "perspectives", "counterfactuals", "false_belief"}
    summary = {k:v for k,v in report.items() if k not in details}
    windows = summary.pop("windows")
    print(days, summary, windows, flush=True)
    lines = [f"# {days} simulated days", "", "## Summary", "",
             "```json", json.dumps(summary, indent=2), "```", "",
             "Each day has 16 actions, scripted contact and eight hours of sleep.",
             "Header and memory checks measure templates. Day one uses the mock core.",
             "PPL exponentiates mean sentence loss on 20 validation probes.",
             "Drift is final PPL divided by minimum PPL minus one.",
             "Forgetting is retained mean loss above its running best in nats.",
             "Seen includes barriers. Entered counts distinct occupied tiles.",
             "Objectives count completed projects. Depth counts distinct recorded steps,",
             "including perception. Relationships record contact, without inferring friendship.", "",
             "Window ends | Accepted | End PPL | Recent before | Recent after | New cells | New items | Completed",
             "---|---|---|---|---|---|---|---"]
    for w in windows:
        lines.append(("{end} | {accepted} | {ppl:.3f} | {recent_before:.6f} | "
                      "{recent_after:.6f} | {tiles} | {items} | {completed}").format(**w))
    lines.extend(["", "New items count distinct observed batches. Recent loss uses the same",
                  "fresh training rows before and after sleep, averaged across each window.",
                  "Daily JSON includes contacts, gifts, repairs and every revised observation.",
                  "", "## Resident trust", "", "Day | "+" | ".join(summary["relationships"]),
                  "---|"+"|".join(["---"]*len(summary["relationships"]))])
    for r in report["days"]:
        lines.append(str(r["day"])+" | "+" | ".join(
            f"{v['trust']:.2f}" for v in r["relationships"].values()))
    lines.extend(["", "## Daily results", "",
             "Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves",
             "---|---|---|---|---|---|---|---|---"])
    for r in report["days"]:
        lines.append(("{day} | {stage} | {perplexity:.3f} | {forgetting:.5f} | "
                      "{rollback} | {discovered} | {tiles} | {contacts} | {steps}")
                     .format(contacts=len(r["relationships"]), **r))
    lines.extend(["", "## Free continuations", "",
        "Last sampled morning, before pressure and sleep. JSON strings preserve control",
        "characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON",
        "also records every prompt, score, incident, repair and weekly trigger.", "",
        "```json", json.dumps(report["samples"][-12:], indent=2), "```", "",
        "## Private rule-written examples", "",
        "```json", json.dumps(dict(week=report["journal"][-1:],
            alternative=report["counterfactuals"][-1:]), indent=2), "```"])
    Path(stem+".md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    write(30, "PROOF")
    write(90, "PROOF90")
