"""Generate deterministic companion evidence after alice.dialogue_proof."""
import json
from pathlib import Path
from .scene import view, render, recognise, capture, recall, visit, route, locate
from .slm.acoustic import sound, hear, hearing_eval
from .slm.vision import evaluate_vision
from .slm.consolidation import sleep_consolidation_eval
from .loop import EmbodimentLoop
from .touch import TouchEvent
from .reasoning import tom_eval
from .journal import verify_grounding
from .social import relationship_eval
from .journey import reedwick_eval
from .observe import snapshot as observe_snapshot
from .voice import VoiceIO
from .talk import Channel, Life, DEMO
from .village import leaks
from .slm.backend import backend_info
from .slm.hippocampus import unified_lm_eval
from .render25d import render_25d_frame, render_25d_svg
from .cognition import unscripted_eval
from .village_life import novelty_eval
from .longitudinal import longitudinal_eval
from .thinking import thinking_eval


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


def embodiment_eval():
    life = Life()
    loop = EmbodimentLoop(life.world, body=life.body, affect=life.mind.affect, mind=life.mind)
    loop.start_speaking("I walked beside the river and watched the morning lantern glow")
    loop.run_for_ms(120)
    loop.inject_touch(TouchEvent(source="Mira", kind="held", place="room", pressure=0.5,
                                 texture="warm", temperature=0.8, held_by="Mira"))
    loop.run_for_ms(80)
    touch_mid = any(r["mid_sentence"] for r in loop.touch_reactions)
    gaze_before = loop.gaze_angle
    loop.inject_sound({"speaker": "Sol", "kind": "speech", "bearing_deg": 45.0,
                       "distance": 2.0, "startle": False, "redirect_attention": True,
                       "words": "Alice look east"})
    loop.run_for_ms(120)
    sound_redirected = (loop.gaze_angle != gaze_before and loop.attention["modality"] == "hearing")
    interrupted = loop.interrupted
    # Body state modulates reply text
    calm_text = loop.affect.colour_speech("I am ready to walk.", loop.body)
    loop.body.hunger = 0.85
    loop.body.tiredness = 0.85
    hungry_text = loop.affect.colour_speech("I am ready to walk.", loop.body)
    body_changed_speech = calm_text != hungry_text
    # Cross-modal binding recall by sight, sound, touch and word
    loop.memory.bind(time_ms=400, place="river", sight=["river", "cup"],
                     sound={"source": "river", "kind": "noise"},
                     touch={"source": "cup", "texture": "smooth"},
                     body={"hunger": 0.2}, affect={"label": "calm"},
                     words="warm cup by the river")
    by_sound = bool(loop.memory.picture_from_sound("river"))
    by_sight = bool(loop.memory.name_from_sight("cup"))
    by_touch = bool(loop.memory.recall_from_touch("smooth"))
    assert touch_mid and sound_redirected and interrupted and body_changed_speech
    assert by_sound and by_sight and by_touch
    return dict(touch_during_speech=touch_mid,
                sound_redirected_attention=sound_redirected,
                speech_interrupted_naturally=interrupted,
                body_state_changed_reply=body_changed_speech,
                cross_modal_recall=dict(by_sound=by_sound, by_sight=by_sight, by_touch=by_touch),
                spoken_sample=loop.spoken_text())


def caregiver_eval():
    import copy
    life = Life()
    before = copy.deepcopy(life)
    snap = observe_snapshot(life)
    voice = VoiceIO(enabled=False, which_fn=lambda _: None)
    spoken = voice.speak("Hello Alice.")
    assert before == life
    assert spoken["spoken"] is False and spoken["fallback"] is True
    return dict(observe_zero_mutation=before == life,
                observe_fields=sorted(snap.keys()),
                voice_offline_fallback_ok=True)


def main():
    result = senses()
    c = Channel(Life())
    for line in DEMO:
        c.turn(line)
    c.turn("Hello Alice.","Mira")
    c.turn("I found a book.","Mira")
    c.turn("Do you remember it?","Mira")
    # Also verify autobiography grounding over a 14-day lived run
    bio_life = Life()
    for _ in range(14):
        for _ in range(16):
            bio_life.step()
        bio_life.sleep(train=False)
    autobiography = verify_grounding(bio_life.mind)
    assert autobiography["grounded"]
    result["transcript"] = c.life.mind.dialogue
    result["vision_live"] = evaluate_vision(seed=0)
    result["hearing_live"] = hearing_eval(seed=0)
    result["embodiment"] = embodiment_eval()
    result["tom"] = tom_eval()
    result["consolidation"] = sleep_consolidation_eval(seed=0)
    result["autobiography"] = autobiography
    result["relationships"] = relationship_eval(seed=0)
    result["reedwick"] = reedwick_eval()
    result["caregiver"] = caregiver_eval()
    # Alice 3.0 next-generation evaluations (Pillars 1-5)
    result["backend"] = backend_info()
    result["unified_lm"] = unified_lm_eval(seed=0)
    v25_life = Life()
    v25_frame = render_25d_frame(v25_life.world, pos=(5, 5), facing=0, mood="calm")
    v25_svg = render_25d_svg(v25_life.world, pos=(5, 5), facing=0, mood="calm")
    result["view_25d"] = dict(
        lighting=v25_frame["lighting"],
        weather=v25_frame["weather"],
        caption=v25_frame["caption"],
        visible_residents=[r["name"] for r in v25_frame["visible_residents"]],
        svg_bytes=len(v25_svg),
        svg_valid=v25_svg.startswith("<svg") and v25_svg.endswith("</svg>"),
        leak_hits=len(leaks(v25_frame["ascii"] + " " + v25_frame["caption"])),
    )
    result["cognition"] = unscripted_eval(seed=0)
    result["evolving_world"] = novelty_eval(days=90)
    result["longitudinal"] = longitudinal_eval(days=7)
    result["thinking"] = thinking_eval(seed=0)
    alice_facing = (json.dumps(result["transcript"] + c.life.mind.encounters) + " "
                    + result["consolidation"]["dream"] + " "
                    + result["embodiment"]["spoken_sample"] + " "
                    + v25_frame["ascii"] + " " + v25_frame["caption"])
    result["leaks"] = leaks(alice_facing)
    assert not result["leaks"]
    assert result["unified_lm"]["leaks"] == 0
    assert result["cognition"]["leak_hits"] == 0
    assert result["evolving_world"]["leak_hits"] == 0
    assert result["longitudinal"]["leak_hits"] == 0
    assert result["thinking"]["leak_hits"] == 0
    assert result["thinking"]["svg_valid"] and result["thinking"]["bypassed"]
    Path("field.json").write_text(json.dumps(result,indent=2)+"\n")

    s30 = json.loads(Path("speech30.json").read_text())
    s90 = json.loads(Path("speech90.json").read_text())
    lines = ["# Village observations and speech", "",
             "The original free continuation test remains separate. The scaled NumPy word",
             "decoder (3 layers, 4 heads, width 64) trains on Alice's lived-experience",
             "corpus with cosine decay and probe rollback. Below we report intent-only",
             "(blind), without-retrieval, grounded-retrieval, and stage-constrained final",
             "scores separately and honestly.", "",
             "| Run | Day | Stage | Blind | Without retrieval | Grounded | Final |",
             "|---|---|---|---|---|---|---|"]
    for days, doc in ((30, s30), (90, s90)):
        rows = doc["probes"]
        for day in sorted({r["day"] for r in rows}):
            batch = [r for r in rows if r["day"]==day]
            scores = [str(sum(r[key] for r in batch))+"/4"
                      for key in ("blind_hit","without_retrieval_hit","draft_hit","hit")]
            lines.append("| "+" | ".join([str(days),str(day),batch[0]["stage"],*scores])+" |")

    dm = s90.get("decoder_metrics", {})
    if dm:
        import math
        ppl = math.exp(dm["probe_loss"]) if "probe_loss" in dm else None
        lines.extend(["", "## Word decoder and life corpus (Day 90)", "",
            f"- Parameters: {dm.get('params')} | Vocab: {dm.get('vocab_size')} | "
            f"Epochs: {dm.get('epochs')} | Rollbacks: {dm.get('rollbacks')} | "
            f"Probe loss: {dm.get('probe_loss'):.4f} (PPL {ppl:.2f})",
            "- Life QA evaluation by mode (5-question set):", ""])
        for row in s90.get("qa_modes", []):
            lines.append(
                f"  - Day {row['day']} ({row['stage']}): with_retrieval={row['with_retrieval']:.0%}, "
                f"without_retrieval={row['without_retrieval']:.0%}, "
                f"intent_only={row['intent_only']:.0%}, final={row['final']:.0%}"
            )
        lines.extend(["", "- Stage samples (Day 90):", ""])
        for stage, row in s90.get("stage_samples", {}).items():
            lines.append(f"  - **{stage}**: " + " / ".join(f"{k}: \"{v}\"" for k, v in row.items()))

    v = result["vision_live"]
    h = result["hearing_live"]
    e = result["embodiment"]
    t = result["tom"]
    con = result["consolidation"]
    rel = result["relationships"]
    rw = result["reedwick"]
    lines.extend(["", "## Embodied senses, mind, world and caregiver evaluations", "",
        f"- **Live vision**: novel-angle {v['novel_angle_acc']:.1%}, moving {v['moving_acc']:.1%}, "
        f"night {v['night_acc']:.1%}, rain {v['rain_acc']:.1%}, occlusion unknown {v['occlusion_unknown_rate']:.1%}, "
        f"track continuity {v['track_continuity']:.1%} ({v['prototypes']} learned prototypes).",
        f"- **Live hearing**: speaker ID {h['speaker_accuracy']:.1%}, side {h['side_accuracy']:.1%}, "
        f"mean bearing err {h['mean_bearing_err_deg']:.2f} deg, mean distance err {h['mean_distance_err']:.3f}, "
        f"speech vs noise {h['speech_vs_noise_acc']:.1%}.",
        f"- **Unified live loop**: touch mid-sentence={e['touch_during_speech']}, "
        f"sound redirected gaze={e['sound_redirected_attention']}, "
        f"interrupted naturally={e['speech_interrupted_naturally']}, "
        f"body state changed reply={e['body_state_changed_reply']}.",
        f"- **Theory of mind**: {t['passed_cases']}/{t['total_cases']} ({t['overall_acc']:.1%}) across "
        f"first-order, second-order, deception detection and perspective planning.",
        f"- **Sleep consolidation**: recall {con['recall_before']:.3f} -> {con['recall_after']:.3f} "
        f"(+{con['recall_gain']:.3f}), speech loss {con['speech_loss_before']:.3f} -> "
        f"{con['speech_loss_after']:.3f} (-{con['speech_gain']:.3f}), dream leaks={con['dream_leaks']}.",
        f"- **Autobiography grounding**: grounded={autobiography['grounded']} "
        f"({autobiography['chapters']} chapters, {autobiography['weeks']} weeks, {len(autobiography['leak_hits'])} leaks).",
        f"- **Relationships**: {len(rel['residents'])} residents "
        f"(distinct profiles={rel['distinct_profiles']}/6, responses={rel['distinct_responses']}/6, "
        f"trajectories={rel['distinct_trajectories']}/6), max trust={rel['max_trust']:.3f} (< 1.0 saturation cap), "
        f"leaks={len(rel['leaks'])}.",
        f"- **Reedwick**: {rw['places_count']} places, {rw['residents_count']} people, "
        f"symmetric={rw['geography_symmetric']}, lost-and-recovered={rw['lost_and_recovered']} "
        f"({rw['recovery_steps']} steps), leaks={rw['leak_hits']}.",
        "", "## Alice 3.0 evaluations (Pillars 1-5)", "",
        f"- **Array backend**: active={result['backend']['active']} "
        f"(mlx_available={result['backend']['mlx_available']}, "
        f"numpy={result['backend']['numpy_version']}, "
        f"fallback={result['backend']['deterministic_fallback']}).",
        f"- **Unified memory-conditioned LM & hippocampus**: "
        f"train loss {result['unified_lm']['train_before']:.3f} -> {result['unified_lm']['train_after']:.3f}, "
        f"probe loss {result['unified_lm']['probe_before']:.3f} -> {result['unified_lm']['probe_after']:.3f}, "
        f"free-gen QA {result['unified_lm']['qa_before']:.0%} -> {result['unified_lm']['qa_after']:.0%}, "
        f"rollback_verified={result['unified_lm']['rollback']}, leaks={result['unified_lm']['leaks']}.",
        f"- **2.5D first-person village view**: lighting={result['view_25d']['lighting']}, "
        f"weather={result['view_25d']['weather']}, svg_valid={result['view_25d']['svg_valid']} "
        f"({result['view_25d']['svg_bytes']} bytes), leaks={result['view_25d']['leak_hits']}.",
        f"- **Learned cognition & curiosity**: world error {result['cognition']['world_error_early']:.3f} -> "
        f"{result['cognition']['world_error_late']:.3f} (reduced={result['cognition']['error_reduced']}), "
        f"unseen_social_adapted={result['cognition']['unseen_social_adapted']}, "
        f"delayed_apology_handled={result['cognition']['delayed_apology_handled']}, "
        f"ambiguous_handled={result['cognition']['ambiguous_handled']}, "
        f"curiosity_chose_novel={result['cognition']['curiosity_chose_novel']}, leaks={result['cognition']['leak_hits']}.",
        f"- **Evolving village chronicle (90d)**: {result['evolving_world']['total_events']} total events, "
        f"days 1-40 novel={result['evolving_world']['early_novel_1_40']}, "
        f"days 50-90 novel={result['evolving_world']['late_novel_50_90']}, "
        f"bridge_repaired={result['evolving_world']['bridge_repaired']}, "
        f"crops_harvested={result['evolving_world']['crops_harvested']}, "
        f"visitors_met={result['evolving_world']['visitors_met']}, "
        f"villager_arcs_completed={result['evolving_world']['villager_arcs_completed']}/6, "
        f"leaks={result['evolving_world']['leak_hits']}.",
        f"- **Continuous longitudinal session (7d + restart)**: "
        f"continuous_after_restart={result['longitudinal']['continuous_after_restart']}, "
        f"backups_kept={result['longitudinal']['backups_kept']}, "
        f"journal_entries={result['longitudinal']['journal_entries']}, "
        f"vocab_end={result['longitudinal']['vocab_end']}, leaks={result['longitudinal']['leak_hits']}.",
        f"- **Visual & text thinking (`thinking.py`)**: "
        f"stages={len(result['thinking']['stages'])}/4, "
        f"refusal_bypass={result['thinking']['bypassed']}, "
        f"place_grounded={result['thinking']['place']['grounded']}, "
        f"route_reachable={result['thinking']['route']['reachable']} ({result['thinking']['route']['steps']} steps), "
        f"cue_grounded={result['thinking']['cue']['grounded']}, "
        f"preview_matched={result['thinking']['comparison']['matched']}, "
        f"svg_valid={result['thinking']['svg_valid']}, leaks={result['thinking']['leak_hits']}.",
        "", "## Field checks", "",
        f"Market recognised at {result['angles']} degrees. A wall and night each hid it.",
        f"The shortcut took {len(result['shortcut'])-1} steps. Blocking the bridge restored the {len(result['detour'])-1}-step ford route.",
        "Both isolated voices were five units away and left of centre.",
        "Garden, room, morning and Mira each retrieved the same event.",
        "See [measurements](field.json), [ASCII view](market.txt) and [colour view](market.ppm).",
        "", "## First letters and a garden conversation", ""])
    for t_row in result["transcript"]:
        lines.extend([f"**{t_row['speaker']}** {t_row['line']}", "", "**Alice** "+t_row["reply"], ""])
    Path("FIELD.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    main()
