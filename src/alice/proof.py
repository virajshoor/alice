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
        rows.append(dict(day=day, mood=m.affect.mood,
                         drives={k:v.level for k,v in m.drives.levels().items()},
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
    return dict(days=rows, milestones=life.learning["milestones"],
                refusal_integrity=sum(r["refusal"] for r in rows)/days,
                state_header=sum(checks)/len(checks) if checks else None,
                mean_forgetting=sum(max(0,r["forgetting"]) for r in rows)/days)


def main():
    report = run()
    Path("proof.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    summary = {k:v for k,v in report.items() if k != "days"}
    print(summary)
    lines = ["# Thirty simulated days", "", f"`{json.dumps(summary)}`", "",
             "Each row follows 16 autonomous actions, caregiver contact and eight hours of sleep.",
             "State consistency measures the deterministic header on 29 trained turns.",
             "Probe PPL uses one separate sentence. Replay loss change is candidate minus prior CE.",
             "Forgetting is excess CE above the best retained checkpoint on the first eight examples.",
             "Moves and distinct tiles are cumulative. See proof.json for individual observations.", "",
             "Day | Stage | Parameters | Probe PPL | Replay loss change | Rollback | Tiles | Moves",
             "---|---|---|---|---|---|---|---"]
    for r in report["days"]:
        lines.append("{day} | {stage} | {params} | {perplexity:.3f} | {replay_delta:.5f} | "
                     "{rollback} | {visited} | {steps}".format(**r))
    Path("PROOF.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    main()
