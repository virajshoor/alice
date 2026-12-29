"""Paired probes on untouched day snapshots, before the nightly transition."""
import json
from pathlib import Path
from .proof import run
from .slm.dialogue import Speech, evaluate_qa, stage_samples
from .slm.growth import STAGES
from .memory import words
from .village import leaks


def measure(days):
    probes = []
    qa_modes = []
    samples_by_stage = {}
    decoder_metrics = {}
    def observe(day, life):
        nonlocal samples_by_stage, decoder_metrics
        m = life.mind
        core = Speech(m)
        decoder_metrics = dict(core.metrics)
        place = m.landmarks[m.route[-1]]["place"]
        for kind, value in (("name","Alice"), ("where",place),
                            ("feel",m.affect.label()), ("need",m.drives.strongest())):
            blind = core.decode(kind,value,m.stage,raw=True,blind=True)
            no_ret = core.decode(kind,value,m.stage,raw=True,retrieval=False)
            draft = core.decode(kind,value,m.stage,raw=True)
            reply = core.decode(kind,value,m.stage)
            probes.append(dict(day=day, stage=STAGES[m.stage], intent=kind, expected=value,
                               blind=blind, blind_hit=value.casefold() in words(blind),
                               without_retrieval=no_ret,
                               without_retrieval_hit=value.casefold() in words(no_ret),
                               supplied=kind!="name", draft=draft, reply=reply,
                               draft_hit=value.casefold() in words(draft),
                               hit=value.casefold() in words(reply)))
        qa_modes.append(dict(day=day, stage=STAGES[m.stage], **evaluate_qa(m)))
        samples_by_stage = {STAGES[s]: row for s, row in stage_samples(m).items()}
    report = run(days,observe)
    assert not leaks(" ".join(x["reply"] for x in probes))
    assert not leaks(json.dumps(samples_by_stage))
    assert not report["integrity"]["leaks"] and not report["integrity"]["contradictions"]
    assert report["refusal_integrity"] == 1
    return dict(days=days, probes=probes, qa_modes=qa_modes,
                stage_samples=samples_by_stage, decoder_metrics=decoder_metrics,
                **{k:report[k] for k in
                ("final_ppl","integrity","refusal_integrity","generation","sample_count")})


if __name__ == "__main__":
    for days in (30,90):
        Path(f"speech{days}.json").write_text(json.dumps(measure(days),indent=2)+"\n")
