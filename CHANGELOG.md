# Alice

## 3.1.0

### Visual & text thinking (`src/alice/thinking.py`)
- Added pure-stdlib `TextThinker` (stage-aware 0–3 inner monologue weighing affect, drives, goals, memory, and social state while honoring refusal bypass when `mind.ended` is set) and `VisualThinker` (remembered place sketches, BFS route visualization avoiding obstacles, cross-modal cue imagery from bindings/encounters/landmarks, next-view prediction, and visual expectation vs observation surprise comparison — all rendered as ASCII and standalone XML-valid SVG).
- Added unified `ThinkingEngine` with bounded thought history persisted on `Mind.thoughts` (max 64) and deterministic `thinking_eval(seed=0)` wired into `src/alice/field_report.py`.
- Wired thinking into `EmbodimentLoop` (`"thinking": 120ms` tick), `Channel` (`respond()`, `think()`, `live_state()`), the web UI ("Inner thoughts (text + mind's eye)" panel + `/think` endpoint + "Reflect & picture" button), read-only `observe.snapshot()` / `format_observation()`, and the CLI (`/think [cue]` in both `alice.cli` and `alice.talk`).

### Public release polish, licensing & CI
- Added MIT [LICENSE](LICENSE) (`Copyright (c) 2026 Viraj Shoor`) permitting derivative works with attribution and no warranty/liability.
- Added PEP 621 [pyproject.toml](pyproject.toml) (`alice-village` 3.1.0, optional `slm` extra for NumPy, console scripts `alice-cli`, `alice-talk`, `alice-demo`, `alice-longitudinal`), GitHub Actions CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)), and expanded `.gitignore`.
- Standardized test imports so `python3 -m unittest discover tests` passes cleanly both with and without `PYTHONPATH=src`.

## 3.0.0

### Pillar 1 — Unified memory-conditioned LM, hippocampus & optional MLX backend
- Added pluggable array backend (`src/alice/slm/backend.py`) that detects Apple Silicon MLX when installed and falls back deterministically to NumPy (`active=numpy`, `numpy=2.5.5`, zero extra dependencies).
- Added fast-vs-slow hippocampal consolidation (`src/alice/slm/hippocampus.py`) with low-rank output-projection updates, episodic memory-conditioned free generation, and strict held-out probe rollback (`unified_lm_eval(seed=0)`: train loss `5.689 -> 1.350`, probe loss `5.633 -> 4.589`, free-gen QA `0% -> 100%`, `rollback_verified=True`, `0` leaks), wired into nightly sleep growth (`src/alice/slm/growth.py`).

### Pillar 2 — Live 2.5D embodiment in CLI/Web UI & offline two-way voice
- Added first-person 2.5D procedural village renderer (`src/alice/render25d.py`) producing ASCII and valid inline SVG views (`1,711` bytes, time-of-day lighting, rain/fog weather, landmark silhouettes, nearby residents, `0` leaks).
- Wired `EmbodimentLoop` directly into caregiver conversation (`src/alice/talk.py`): background live ticks (`--live`), `/live`, `/touch`, `/sound`, and `/view25d` in both CLI and web UI (live SVG panel + touch/sound event controls), plus offline two-way voice (`src/alice/voice.py`: piper-first TTS and `whisper-cli`/`whisper.cpp` STT via `shell=False`, cleanly degrading to text).

### Pillar 3 — Learned world & social predictors + epistemic curiosity
- Added learned online predictors (`src/alice/cognition.py`) integrated into `Life` (`src/alice/life.py`): `WorldPredictor` reduces action-effect prediction error (`0.200 -> 0.000`), `SocialPredictor` generalizes to unseen residents, delayed apologies, and ambiguous tone, and `EpistemicCuriosity` selects high-information-gain goals (`curiosity_chose_novel=True`, `0` leaks).

### Pillar 4 — Evolving village chronicle (breaking the Day-40 novelty plateau)
- Added open-ended village chronicle (`src/alice/village_life.py`) layered cleanly alongside `CheckedWorld` (preserving `0` contradictions across 2,160 hours): seasonal crop planting/harvesting (`4` harvests), multi-day bridge storm & cooperative repair (`bridge_repaired=True`), 5 named visiting travelers, 6/6 completed villager multi-week arcs, and persistent Alice-placed artefacts (`74` events over 90 days; `37` novel days 1–40, `23` novel days 50–90, `0` leaks).

### Pillar 5 — One Continuous Alice longitudinal runner
- Added continuous life runner (`src/alice/longitudinal.py`) with `DailySession` wake/live/talk/sleep cycles, rolling versioned backups (`backups_kept=3`), JSONL longitudinal metrics (`vocab`, `probe_ppl`, `trust`, `novelty`, `leaks`, `refusals`), markdown progress reports, and `--admin`-guarded reset (`longitudinal_eval(days=7)`: `continuous_after_restart=True`, `7` journal entries, `0` leaks).

### Verification & release
- Extended `src/alice/field_report.py` with deterministic Pillar 1–5 evaluations and leak assertions, expanded test suite from 152 to **191 passing tests** (+39 new tests, 0 weakened/deleted), verified 10/10 byte-identical proof artifacts across two independent runs (`SHA256SUMS` 10/10 OK), and bumped version to `3.0.0`.

## 2.0.0

### Phase A — Speech, the boss fight
- Added lived-experience corpus builder (`src/alice/slm/corpus.py`) with provenance tags, deduplication, stage balancing, and daily corpus/vocabulary tracking (vocab grows from 16 on Day 1 to 762 on Day 30 and 843 on Day 90).
- Scaled the nightly BPE decoder (70,272 -> 94,848 params) and training loop (`AdamW` weight decay, cosine LR schedule, mini-batching, grad clipping, held-out probe rollback), reducing validation PPL from 18.024 -> 15.335 (30d) and 19.218 -> 15.668 (90d; min 14.472) with zero forgetting blowups.
- Scaled the NumPy word decoder (`src/alice/slm/dialogue.py`: 3 layers, 4 heads, width 64, 112,128 params) with cosine LR decay, probe rollback, grounded episodic retrieval, 4 developmental speech stages, and separate `with_retrieval` / `without_retrieval` / `intent_only` / `final` life QA evaluation.
- Added multi-turn conversation depth (`mind.py`, `talk.py`): topic memory across turns and days, follow-up & unprompted questions, verbal disagreement and repair, and manners feedback applying to Viraj as well as villagers.

### Phase B — Senses, live and embodied
- Added learned live first-person vision (`src/alice/slm/vision.py`): `VisionStream` with glance/normal/squint effort modes, motion/change detection, cross-frame tracking, learned prototype recognition replacing supervised colour signatures, day/night/rain degradation, and occlusion-as-unknown.
- Added live hearing (`src/alice/slm/acoustic.py`, `src/alice/hearing.py`): learned speaker recognition by voice, bearing/distance localisation, speech-vs-noise classification, startle/habituation, quiet-place preference, and natural mid-sentence interruption.
- Added touch, interoception, live affect speech colouring, and a unified non-blocking `EmbodimentLoop` (`src/alice/touch.py`, `src/alice/body.py`, `src/alice/affect.py`, `src/alice/loop.py`) with multimodal memory binding and cross-modal recall.

### Phase C — Mind
- Extended theory of mind and planning (`src/alice/reasoning.py`): second-order beliefs, deception vs honest-mistake detection, perspective-taking planning (20/20 eval), and `MultiDayPlan` with resource constraints, contingencies, revision, and verbal explanation.
- Extended autobiography and weekly grounding (`src/alice/self_model.py`, `src/alice/journal.py`): evolving favourites, recorded value conflicts, and `verify_grounding()` replay check guaranteeing no invented events.
- Added sleep replay consolidation (`src/alice/memory.py`, `src/alice/mind.py`, `src/alice/slm/consolidation.py`) with measured forgetting curve and next-day recall/speech gains, plus boredom-driven self-chosen curiosity projects.

### Phase D — World and people
- Enriched the living village (`src/alice/world.py`): resident jobs, hourly routines, seasonal festivals, inter-resident bonds, moods, and item wear/decay while maintaining 0 contradictions and 0 leaks across 90 days (2,160 hours).
- Deepened relationships (`src/alice/social.py`): non-saturating trust tiers (max 0.866), secrets, voluntary apology/repair, meaningful gifts, absence/reunion grief, and six measurably distinct residents (Mira, Sol, Pia, Jun, Ivo, Uma).
- Expanded Reedwick (`src/alice/journey.py`): symmetric 8-place map, 5 named residents, travel preparation, learned routes, lost-and-recover navigation, and changes brought home.

### Phase E — Viraj and Naise
- Added offline voice I/O wrapper with text fallback and JSONL transcripts (`src/alice/voice.py`), read-only caregiver observer and `--admin`-guarded rollback/memory-edit with meta-leak rejection (`src/alice/observe.py`).
- Polished caregiver CLI (`src/alice/cli.py`), local web UI (`src/alice/talk.py`: read-only `/observe` panel and `/ask`), and updated first-conversation demo (`src/alice/demo.py`).

### Phase F — Proof and release
- Regenerated byte-identical 30-day and 90-day proofs (`PROOF.md`, `PROOF90.md`, `FIELD.md`, JSONs, `SHA256SUMS`), expanded test suite from 60 to 152 passing tests, and updated `RELEASE.md` and `README.md`.

## 1.0.0

- Added causal four-head attention, normalization, append-only tokenizer growth,
  original lessons, and raw generation diagnostics alongside the probe budget.
- Added context-specific etiquette, opt-in strict guidance, voluntary repair,
  resident perspectives, delivery replanning and action-effect checks.
- Added weekly first-person entries, questions, a ferry route, four adult
  milestones and trust tiers. Extended JSON saves and CLI inspection.
- Regenerated both proofs. See RELEASE.md for results and limitations.

## Day 1 · 27 Dec 2026

- Added affect, episodic memory, needs, relationships and factual reflection.
- Added a replaceable language interface and deterministic speech with durable refusals.
- Added local JSON snapshots, a CLI, a three-event demo and standard-library tests.

## Day 2

- Added seeded embodied life, limited senses, spatial memory, goals, trust, bounded drift and sleep.
- Added optional local BPE transformer, training, curriculum, widening, replay and rollback.
- Added caregiver commands, simulation saves, a one-day demo and reproducible monthly reports.

## Day 3

- Added 20 held-out validation sentences, rollback against best loss, stratified replay and weekly learning rate restarts.
- Restricted infant training and added elapsed-time and evidence gates with regression.
- Expanded the village to 12×12 with occlusion, persistent resident records and linked objectives.
- Added reproducible 30-day and 90-day reports. The 90-day run stopped accepting updates after day 42.

## Day 4

- Diagnosed the stalled Day 3 checkpoint and added joint probe and recent-loss acceptance, smaller retries, refreshed replay, novelty weighting and extra adolescent capacity.
- Added renewable seasonal items, weather-dependent harvests, festival goods and a two-clue shrine gate.
- Added resident preferences, conflicts, repairs, shared activities, return gifts and private disclosures.
- Added dream recall, changing observations, boredom and evidence for favourites.
- Regenerated 30-day and 90-day reports with ten-day windows and daily trust curves. The finite map still runs out of new cells.
