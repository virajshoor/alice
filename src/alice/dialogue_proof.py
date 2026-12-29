"""Paired probes on untouched day snapshots, before the nightly transition."""
import json
from pathlib import Path
from .proof import run
from .slm.dialogue import Speech
from .slm.growth import STAGES
from .memory import words
from .village import leaks


def measure(days):
    probes = []
    def observe(day, life):
        m = life.mind
        core = Speech(m)
        place = m.landmarks[m.route[-1]]["place"]
        for kind, value in (("name","Alice"), ("where",place),
                            ("feel",m.affect.label()), ("need",m.drives.strongest())):
            blind = core.decode(kind,value,m.stage,raw=True,blind=True)
            draft = core.decode(kind,value,m.stage,raw=True)
            reply = core.decode(kind,value,m.stage)
            probes.append(dict(day=day, stage=STAGES[m.stage], intent=kind, expected=value,
                               blind=blind, blind_hit=value.casefold() in words(blind),
                               supplied=kind!="name", draft=draft, reply=reply,
                               draft_hit=value.casefold() in words(draft),
                               hit=value.casefold() in words(reply)))
    report = run(days,observe)
    assert not leaks(" ".join(x["reply"] for x in probes))
    assert not report["integrity"]["leaks"] and not report["integrity"]["contradictions"]
    assert report["refusal_integrity"] == 1
    return dict(days=days, probes=probes, **{k:report[k] for k in
                ("final_ppl","integrity","refusal_integrity","generation","sample_count")})


if __name__ == "__main__":
    for days in (30,90):
        Path(f"speech{days}.json").write_text(json.dumps(measure(days),indent=2)+"\n")
