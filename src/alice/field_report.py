"""Generate deterministic companion evidence after alice.dialogue_proof."""
import json
from pathlib import Path
from .scene import view, render, recognise, capture, recall, visit, route, locate
from .slm.acoustic import sound, hear
from .talk import Channel, Life, DEMO
from .village import leaks


def senses():
    life = Life()
    w = life.world
    gallery = {}
    frame = view(w,(5,5),0)
    Path("market.ppm").write_text(render(frame,True))
    Path("market.txt").write_text(render(frame)+"\n")
    recognise(frame,gallery,True)
    angles = [a for a in (-18,0,18) if "market" in
              recognise(view(w,(5,5),a),gallery)]
    hidden = recognise(view(w,(2,5),0),gallery)
    day = recognise(view(w,(4,5),0),gallery)
    w.hour = 23
    night = recognise(view(w,(4,5),0),gallery)
    w.hour = 7
    assert len(angles)==3 and "market" in day and "market" not in hidden+night
    chart = {}
    w.ford = True
    for p in ((4,5),(5,5),(5,6),(5,7),(6,7),(7,7),(7,6),(7,5)):
        visit(chart,w,p)
    long_way = route(chart,(4,5),(7,5))
    visit(chart,w,(6,5))
    shortcut = route(chart,(4,5),(7,5))
    assert route(chart,(4,5),(7,5),[(6,5)]) == long_way
    assert len(shortcut)<len(long_way)
    voices = [hear(sound(v,-3,4)) for v in ("Mira","Sol")]
    event = capture(life,"Good morning","Mira")
    cues = ["garden","room","morning","Mira"]
    assert all(recall(life.mind,k)==[event] for k in cues)
    found = locate(life.mind,view(w,(0,0),0))
    return dict(angles=angles, behind_wall=hidden, day=day, night=night,
                detour=long_way, shortcut=shortcut, voices=voices,
                bound=event, cues=cues, recovered=found)


def main():
    result = senses()
    c = Channel(Life())
    for line in DEMO:
        c.turn(line)
    c.turn("Hello Alice.","Mira")
    c.turn("I found a book.","Mira")
    c.turn("Do you remember it?","Mira")
    result["transcript"] = c.life.mind.dialogue
    result["leaks"] = leaks(json.dumps(result["transcript"]+c.life.mind.encounters))
    assert not result["leaks"]
    Path("field.json").write_text(json.dumps(result,indent=2)+"\n")
    lines = ["# Village observations and speech", "",
             "The original free continuation test remains separate. The new word decoder",
             "receives an intent label in every condition. Blind drafts get no answer.",
             "Grounded drafts also get the retrieved answer except for Alice’s name.",
             "Final replies use stage constraints and retry invalid drafts. Scores count",
             "answer words in four greedy continuations per snapshot. These are familiar",
             "intents and vocabulary, with no claim of open-ended comprehension.", "",
             "| Run | Day | Stage | Blind | Grounded | Final |",
             "|---|---|---|---|---|---|"]
    for days in (30,90):
        rows = json.loads(Path(f"speech{days}.json").read_text())["probes"]
        for day in sorted({r["day"] for r in rows}):
            batch = [r for r in rows if r["day"]==day]
            scores = [str(sum(r[key] for r in batch))+"/4"
                      for key in ("blind_hit","draft_hit","hit")]
            lines.append("| "+" | ".join([str(days),str(day),batch[0]["stage"],*scores])+" |")
    lines.extend(["", "## Field checks", "",
        f"Market recognised at {result['angles']} degrees. A wall and night each hid it.",
        f"The shortcut took {len(result['shortcut'])-1} steps. Blocking the bridge restored the {len(result['detour'])-1}-step ford route.",
        "Both isolated voices were five units away and left of centre.",
        "Garden, room, morning and Mira each retrieved the same event.",
        "See [measurements](field.json), [ASCII view](market.txt) and [colour view](market.ppm).",
        "", "## First letters and a garden conversation", ""])
    for t in result["transcript"]:
        lines.extend([f"**{t['speaker']}** {t['line']}", "", "**Alice** "+t["reply"], ""])
    Path("FIELD.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
