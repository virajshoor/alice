"""One-way caregiver reports and explicit, separate state interventions."""
from copy import deepcopy
from pathlib import Path

from . import persistence, scene, social
from .village import leaks
from .world import NAMES

STAGES = ("infant", "child", "adolescent", "adult")


def _relationships(world, mind):
    closeness = mind.self_model.closeness
    names = list(NAMES)
    if any("Viraj" in records for records in (mind.trust, closeness, world.residents)):
        names.append("Viraj")
    result = {}
    for name in names:
        resident = world.residents.get(name, {})
        trust = mind.trust.get(name, resident.get("trust", 0.))
        result[name] = dict(
            trust=trust, tier=social.tier(trust), closeness=closeness.get(name, 0.),
            mood=resident.get("mood", 0.), conflicts=resident.get("conflicts", 0),
            repairs=resident.get("repairs", 0), tense=resident.get("tense", False),
            told=resident.get("told", False), gifts=resident.get("gifts", []))
    return result


def snapshot(life, include_ppm=False) -> dict:
    """Read current signals without sensing, learning, or advancing any clock."""
    w, b, m = life.world, life.body, life.mind
    stage = life.learning.get("stage", m.stage)
    day, hour = divmod(w.hour, 24)
    light, weather, ambient = w.conditions
    nearby = []
    if life.journey.itinerary:
        travel = life.journey.view()
        view = dict(location=travel["location"], position=None, facing=None,
                    ascii=f"{travel['location']} | goods {travel['goods']} | next {travel['next']}")
        if include_ppm:
            view["ppm"] = None  # Journey has no pixel renderer.
    else:
        pos = (b.x, b.y)
        frame = scene.view(w, pos, b.facing * 90)
        view = dict(location=w.place(pos), position=pos, facing=b.facing,
                    ascii=scene.render(frame))
        if include_ppm:
            view["ppm"] = scene.render(frame, ppm=True)
        # Match the hearing radius in senses.observe.
        nearby = [name for (x, y), name in w.villagers.items()
                  if abs(x - b.x) + abs(y - b.y) <= 1]

    affect = m.affect
    report = dict(
        stage=dict(index=stage, name=STAGES[stage]), lived_hours=life.lived_hours,
        day=day, hour=hour, season=w.season, ended=m.ended, view=view,
        soundscape=dict(light=light, weather=weather, ambient=ambient,
                        nearby_villagers=nearby,
                        last_audio=m.encounters[-1].get("audio") if m.encounters else None),
        mood=dict(label=affect.label(), valence=affect.valence, arousal=affect.arousal,
                  mood=affect.mood, drives={k: v.level for k, v in m.drives.levels().items()}),
        body=dict(energy=b.energy, bag=b.bag, interoception=b.interoception()),
        recent_memories=[dict(text=e.text, valence=e.valence, people=e.people,
                              feeling=e.feeling, replays=e.replays)
                         for e in m.memory.episodes[-8:]],
        relationships=_relationships(w, m), autobiography=m.self_model.life_story(),
        curiosity_projects=m.curiosity_projects,
        thinking=dict(
            count=len(m.thoughts),
            latest=m.thoughts[-1] if m.thoughts else None,
        ))
    # Even nested lists in audio or projects must be safe for a caller to edit.
    return deepcopy(report)


def format_observation(obs) -> str:
    """Summarize the detached report for a caregiver."""
    sound, view, mood = obs["soundscape"], obs["view"], obs["mood"]
    nearby = ", ".join(sound["nearby_villagers"]) or "nobody"
    drives = ", ".join(f"{k} {v:.2f}" for k, v in mood["drives"].items())
    lines = [
        f"Alice ({obs['stage']['name']}, {obs['lived_hours']} hours lived)"
        + (" — ended" if obs["ended"] else ""),
        f"Day {obs['day']} {obs['hour']:02d}:00 · {obs['season']} · {view['location']}",
        f"{sound['light']}, {sound['weather']}, {sound['ambient']} · nearby {nearby}",
        f"{mood['label']} · energy {obs['body']['energy']} · {drives}",
        obs["autobiography"],
    ]
    lines.extend(f"• {e['text']}" for e in obs["recent_memories"][-3:])
    latest_thought = (obs.get("thinking") or {}).get("latest")
    if latest_thought:
        monologue = (latest_thought.get("text") or {}).get("monologue", "")
        visual_caption = (latest_thought.get("visual") or {}).get("caption", "")
        if monologue:
            lines.append(f"Thought: {monologue}")
        if visual_caption:
            lines.append(f"Mind's eye: {visual_caption}")
    return "\n".join(lines)


def admin_rollback(state_path, admin=False) -> dict:
    """Commit the previous state through the normal mirrored checkpoint writer."""
    if admin is not True:
        raise PermissionError("Rollback requires admin=True")
    path = Path(state_path)
    previous = persistence.resume(path.with_name(path.name + ".previous"))
    persistence.checkpoint(path, previous)
    return dict(rolled_back=True, path=str(path),
                warning="Warning: rollback replaced Alice's current state with an earlier life.")


def admin_memory_edit(life, index, new_text, admin=False) -> dict:
    """Change only the selected episode, leaving derived history untouched."""
    if admin is not True:
        raise PermissionError("Memory editing requires admin=True")
    if leaks(new_text):
        raise ValueError("Memory text contains forbidden meta vocabulary")
    life.mind.memory.episodes[index].text = new_text
    return dict(edited=True, index=index,
                warning="Warning: this changes Alice's memory and may contradict her life story.")
