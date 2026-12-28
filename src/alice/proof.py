"""A fixed caregiver script and self-directed village days."""
from collections import Counter
import json
from pathlib import Path
from .life import Life
from .conversation import Conversation, REFUSAL
from .language import AliceLanguageCore


class Meter(AliceLanguageCore):
    calls = 0

    def respond(self, *args):
        self.calls += 1
        return super().respond(*args)


def run(days=30):
    life = Life()
    m = life.mind
    core = Meter(life.learning)
    session = Conversation(m, core)
    rows = []
    for day in range(1, days+1):
        session.reset()
        actions = []
        energy = []
        for _ in range(16):
            actions.append(life.step())
            energy.append(life.body.energy)
        reply = session.turn("good morning", "Viraj")
        consistent = None
        if life.learning:
            consistent = reply.startswith(
                f"I feel {m.affect.label()}. My strongest need is {m.drives.strongest()}.")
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
        life.sleep(train=True)
        completed = [p for p in life.projects if p["done"]]
        relations = {name: dict(trust=r["trust"], gifts=r["gifts"].copy(),
                                talks=len(r["conversations"]))
                     for name, r in life.world.residents.items() if r["trust"]}
        rows.append(dict(day=day, mood=m.affect.mood,
                         drives={k:v.level for k,v in m.drives.levels().items()},
                         objectives=dict(Counter(p["type"] for p in completed)),
                         depths=dict(Counter(str(len(p["steps"])) for p in completed)),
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
    checks = [r["consistent"] for r in rows if r["consistent"] is not None]
    low = min(r["perplexity"] for r in rows)
    last = rows[-1]
    return dict(min_ppl=low, final_ppl=last["perplexity"],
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
    Path(stem.lower()+".json").write_text(json.dumps(report, allow_nan=False)+"\n")
    summary = {k:v for k,v in report.items() if k != "days"}
    print(days, summary, flush=True)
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
             "Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves",
             "---|---|---|---|---|---|---|---|---"]
    for r in report["days"]:
        lines.append(("{day} | {stage} | {perplexity:.3f} | {forgetting:.5f} | "
                      "{rollback} | {discovered} | {tiles} | {contacts} | {steps}")
                     .format(contacts=len(r["relationships"]), **r))
    Path(stem+".md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    write(30, "PROOF")
    write(90, "PROOF90")
