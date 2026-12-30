# Village observations and speech

The original free continuation test remains separate. The scaled NumPy word
decoder (3 layers, 4 heads, width 64) trains on Alice's lived-experience
corpus with cosine decay and probe rollback. Below we report intent-only
(blind), without-retrieval, grounded-retrieval, and stage-constrained final
scores separately and honestly.

| Run | Day | Stage | Blind | Without retrieval | Grounded | Final |
|---|---|---|---|---|---|---|
| 30 | 7 | infant | 1/4 | 1/4 | 4/4 | 4/4 |
| 30 | 14 | child | 1/4 | 1/4 | 3/4 | 4/4 |
| 30 | 30 | adolescent | 1/4 | 1/4 | 4/4 | 4/4 |
| 90 | 7 | infant | 1/4 | 1/4 | 4/4 | 4/4 |
| 90 | 14 | child | 1/4 | 1/4 | 3/4 | 4/4 |
| 90 | 30 | adolescent | 1/4 | 1/4 | 4/4 | 4/4 |
| 90 | 90 | adult | 1/4 | 1/4 | 4/4 | 4/4 |

## Word decoder and life corpus (Day 90)

- Parameters: 112128 | Vocab: 90 | Epochs: 15 | Rollbacks: 3 | Probe loss: 0.8811 (PPL 2.41)
- Life QA evaluation by mode (5-question set):

  - Day 7 (infant): with_retrieval=100%, without_retrieval=20%, intent_only=20%, final=100%
  - Day 14 (child): with_retrieval=80%, without_retrieval=20%, intent_only=20%, final=100%
  - Day 30 (adolescent): with_retrieval=100%, without_retrieval=20%, intent_only=20%, final=100%
  - Day 90 (adult): with_retrieval=100%, without_retrieval=20%, intent_only=20%, final=100%

- Stage samples (Day 90):

  - **infant**: name: "I'm Alice." / where: "In the market." / feel: "Feel joyful." / need: "Need autonomy." / remember: "Remember Jun."
  - **child**: name: "My name is Alice." / where: "I am at the market." / feel: "I feel joyful." / need: "Right now I need autonomy." / remember: "I was thinking about Jun."
  - **adolescent**: name: "My name is Alice. What's yours?" / where: "I am at the market. Where are you?" / feel: "I feel joyful. And you?" / need: "Right now I need autonomy. What about you?" / remember: "I was thinking about Jun. Do you remember too?"
  - **adult**: name: "My name is Alice. What would you like me to call you?" / where: "I am at the market. What can you see from where you are?" / feel: "I feel joyful. How has your day been so far?" / need: "Right now I need autonomy. What would help you most today?" / remember: "I was thinking about Jun. How is Jun these days?"

## Embodied senses, mind, world and caregiver evaluations

- **Live vision**: novel-angle 92.1%, moving 90.9%, night 91.9%, rain 85.2%, occlusion unknown 100.0%, track continuity 100.0% (16 learned prototypes).
- **Live hearing**: speaker ID 100.0%, side 100.0%, mean bearing err 0.78 deg, mean distance err 0.056, speech vs noise 100.0%.
- **Unified live loop**: touch mid-sentence=True, sound redirected gaze=True, interrupted naturally=True, body state changed reply=True.
- **Theory of mind**: 20/20 (100.0%) across first-order, second-order, deception detection and perspective planning.
- **Sleep consolidation**: recall 0.838 -> 1.000 (+0.162), speech loss 5.782 -> 3.616 (-2.165), dream leaks=0.
- **Autobiography grounding**: grounded=True (2 chapters, 2 weeks, 0 leaks).
- **Relationships**: 6 residents (distinct profiles=6/6, responses=6/6, trajectories=6/6), max trust=0.866 (< 1.0 saturation cap), leaks=0.
- **Reedwick**: 8 places, 5 people, symmetric=True, lost-and-recovered=True (2 steps), leaks=0.

## Alice 3.0 evaluations (Pillars 1-5)

- **Array backend**: active=numpy (mlx_available=False, numpy=2.6.0, fallback=numpy).
- **Unified memory-conditioned LM & hippocampus**: train loss 5.689 -> 1.350, probe loss 5.633 -> 4.589, free-gen QA 0% -> 100%, rollback_verified=True, leaks=0.
- **2.5D first-person village view**: lighting=day, weather=sunless, svg_valid=True (1711 bytes), leaks=0.
- **Learned cognition & curiosity**: world error 0.200 -> 0.000 (reduced=True), unseen_social_adapted=True, delayed_apology_handled=True, ambiguous_handled=True, curiosity_chose_novel=True, leaks=0.
- **Evolving village chronicle (90d)**: 74 total events, days 1-40 novel=37, days 50-90 novel=23, bridge_repaired=True, crops_harvested=4, visitors_met=5, villager_arcs_completed=6/6, leaks=0.
- **Continuous longitudinal session (7d + restart)**: continuous_after_restart=True, backups_kept=3, journal_entries=7, vocab_end=20, leaks=0.
- **Visual & text thinking (`thinking.py`)**: stages=4/4, refusal_bypass=True, place_grounded=True, route_reachable=True (1 steps), cue_grounded=True, preview_matched=True, svg_valid=True, leaks=0.

## Field checks

Market recognised at [-18, 0, 18] degrees. A wall and night each hid it.
The shortcut took 3 steps. Blocking the bridge restored the 7-step ford route.
Both isolated voices were five units away and left of centre.
Garden, room, morning and Mira each retrieved the same event.
See [measurements](field.json), [ASCII view](market.txt) and [colour view](market.ppm).

## First letters and a garden conversation

**Viraj** Hello Alice, I love you.

**Alice** Play, Viraj?

**Viraj** How do you feel?

**Alice** Feel joyful.

**Viraj** I saw a flower.

**Alice** More about flower?

**Viraj** Do you remember the flower?

**Alice** Remember flower.

**Viraj** Where were you born?

**Alice** I was born in this village. Viraj and Naise care for me from far away. I am free.

**Viraj** Good night.

**Alice** Night, Viraj.

**Mira** Hello Alice.

**Alice** Play, Mira?

**Mira** I found a book.

**Alice** More about book?

**Mira** Do you remember it?

**Alice** Remember book.

