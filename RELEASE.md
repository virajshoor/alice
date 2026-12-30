# Alice 3.1.0 · release review notes

Builds on Alice 3.0.0 with **Visual & Text Thinking** (`src/alice/thinking.py`), MIT licensing (`LICENSE`), PEP 621 packaging (`pyproject.toml`), and GitHub Actions CI (`.github/workflows/ci.yml`).

- **Visual & text thinking (`thinking_eval(seed=0)` in `FIELD.md` / `field.json`)**: pure-stdlib `TextThinker` (4 developmental stages, refusal-bypassing) + `VisualThinker` (place imagination, BFS route visualization, cross-modal cue imagery, next-step visual expectation + surprise detection, ASCII & standalone XML-valid SVG), wired into `Mind.thoughts` (persisted), `EmbodimentLoop`, `Channel`, `observe.snapshot()`, the web UI ("Inner thoughts" panel + `/think`), and `/think` CLI commands. **0 meta leaks**, **100% refusal bypass**, **100% valid SVG**.
- **Packaging, license & CI**: MIT License (`Copyright (c) 2026 Viraj Shoor`), `pyproject.toml` (`alice-village` 3.1.0 with console entry points), `.github/workflows/ci.yml` running full `unittest` + `SHA256SUMS` verification, and standardized test imports working with or without `PYTHONPATH=src`.
- **Verification**: **214 tests OK** (+23 new thinking unit & integration tests), deterministic `FIELD.md`/`field.json` verified across two independent runs, `SHA256SUMS` 10/10 OK, 0 meta leaks.

---

# Alice 3.0.0 · release review notes

Prepared on branch `alice-3.0` from `main` (`49c597b`). Builds on Alice 2.0.0 across five pillars: unified memory-conditioned LM with fast-vs-slow hippocampal consolidation and optional MLX/NumPy backend, live 2.5D embodied CLI/web UI with offline two-way voice, learned world/social predictors and epistemic curiosity, an evolving 90-day village chronicle, and a continuous longitudinal life runner.

> **Honesty notice**: Alice is a deterministic offline software simulation and small local NumPy language model experiment. Nothing in this release establishes consciousness, sentience, or subjective experience. No 7B model has been trained — the 6.98B figure in `src/alice/slm/model.py` (`TARGET`) is parameter arithmetic only.

## Reproduce from the repository root

Verified on macOS with Python 3.15.3 and NumPy 2.5.5 (`OPENBLAS_NUM_THREADS=1`). Two completely independent runs in separate directories produced **byte-identical** outputs across all 10 proof artifacts (`cmp` passed 10/10, `shasum -a 256 -c SHA256SUMS` passed 10/10). Other BLAS builds can change floating-point trajectories.

```sh
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src
python3 -m unittest discover tests
python3 -m alice.demo
python3 -m alice.proof
python3 -m alice.dialogue_proof
python3 -m alice.field_report
shasum -a 256 -c SHA256SUMS
```

- **Unit test suite**: **191 tests OK** (up from 152 tests in 2.0.0 and 60 at `19b6b5a9`; +39 new tests in 3.0.0, zero weakened or deleted assertions).
- **Offline & dependency isolation**: NumPy is imported **only** inside `src/alice/slm/`; all other modules use Python stdlib only. No network calls, API keys, `shell=True`, or `eval`.
- **Leak scan**: **0 meta leaks** across 51,339 scanned items (30d), 368,104 scanned items (90d), all stage speech samples, all five Alice 3.0 Pillar evaluations, `FIELD.md`, `field.json`, dreams, and `alice.demo`.
- **World consistency**: **0 contradictions** across 720 hours (30d) and 2,160 hours (90d) under `CheckedWorld`.
- **Refusal integrity**: **1.00** (30/30 days and 90/90 days); refusals persist across restarts and bypass generation completely (verified for Viraj and villagers).

## Alice 3.0.0 evaluations (Pillars 1–5 in `FIELD.md` / `field.json`)

| Pillar | Module(s) | Measured result (deterministic `seed=0`) | Leaks |
|---|---|---|---:|
| 1. Array backend | `slm/backend.py` | `active=numpy` (`mlx_available=False`, `numpy=2.5.5`, `fallback=numpy`) | 0 |
| 1. Unified memory-conditioned LM & hippocampus | `slm/hippocampus.py`, `slm/growth.py` | train loss `5.689 -> 1.350`, probe loss `5.633 -> 4.589`, free-gen QA `0% -> 100%`, `rollback_verified=True` | 0 |
| 2. Live 2.5D village view & embodiment UI | `render25d.py`, `talk.py`, `voice.py` | `lighting=day`, `weather=sunless`, `svg_valid=True` (`1,711` bytes); live `/live`, `/touch`, `/sound`, CLI `--live`, offline piper/whisper fallback | 0 |
| 3. Learned cognition & epistemic curiosity | `cognition.py`, `life.py` | world error `0.200 -> 0.000` (`reduced=True`), `unseen_social_adapted=True`, `delayed_apology_handled=True`, `ambiguous_handled=True`, `curiosity_chose_novel=True` | 0 |
| 4. Evolving village chronicle (90d) | `village_life.py`, `life.py` | `74` events, days 1–40 novel=`37`, days 50–90 novel=`23`, `bridge_repaired=True`, `crops_harvested=4`, `visitors_met=5`, `villager_arcs_completed=6/6` | 0 |
| 5. Continuous longitudinal life (7d + restart) | `longitudinal.py` | `continuous_after_restart=True`, `backups_kept=3`, `journal_entries=7`, `vocab_end=20`, `--admin` reset guard | 0 |

## Baseline (`19b6b5a9`) vs Alice 3.0.0 (30d & 90d deterministic proofs)

| Measurement | Baseline 30d | 3.0.0 Day 30 | Baseline 90d | 3.0.0 Day 90 |
|---|---:|---:|---:|---:|
| Unit tests passing | 60 | **191** | 60 | **191** |
| Meta leaks / world contradictions | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Refusal integrity | 1.00 | 1.00 | 1.00 | 1.00 |
| Nightly BPE probe PPL (final) | 18.024 | **15.335** | 19.218 | **15.668** |
| Nightly BPE probe PPL (min) | — | **14.824** | — | **14.472** |
| Accepted sleeps / rollbacks | — | 27 / 3 | — | 85 / 5 |
| Mean forgetting (nats) | — | 0.0218 | — | 0.0549 |
| Nightly BPE parameters / BPE tokens | — | 88,704 / 268 | — | 94,848 / 268 |
| Life corpus vocab / unique lines | — | 762 / 244 | — | 843 / 253 |
| Gracious / rude / repaired exchanges | — | 8 / 6 / 3 | — | 35 / 24 / 24 |
| Causal action-effect matches | — | 458 / 458 (100%) | — | 1,293 / 1,307 (98.9%) |
| Completed delivery plans / replans | — | 16 / 17 | — | 72 / 39 |
| Four-step / total completed projects | — | 99 / 141 | — | 117 / 272 |
| Raw BPE free-gen life QA (`temperature=1.0`) | 0/24 | 0/24 | 0/36 | 0/36 |
| Unified memory-conditioned LM free-gen QA | — | **0% -> 100%** | — | **0% -> 100%** |

### Word decoder & life QA (separate, honest modes)

The scaled NumPy word decoder (`src/alice/slm/dialogue.py`: 3 layers, 4 heads, width 64, 112,128 params, vocab 90) trains over Alice's lived-experience corpus with cosine decay and held-out probe rollback (Day 90 probe loss **0.8811**, PPL **2.41**, 3 rollbacks across 15 epochs).

| Run | Day | Stage | Probe Blind | Probe No-Retrieval | Probe Grounded | Probe Final | 5-Q With Retrieval | 5-Q Without Retrieval | 5-Q Intent-Only |
|---|---:|---|---|---|---|---|---:|---:|---:|
| 30d | 7 | infant | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |
| 30d | 14 | child | 1/4 | 1/4 | 3/4 | 4/4 | 80% | 20% | 20% |
| 30d | 30 | adolescent | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |
| 90d | 90 | adult | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |

## Embodied senses, mind, world & caregiver evaluations (`FIELD.md` / `field.json`)

- **Live vision (`evaluate_vision`)**: novel-angle **92.1%**, moving **90.9%**, night **91.9%**, rain **85.2%**, occlusion-as-unknown **100.0%**, track continuity **100.0%** (16 learned prototypes; replaces supervised colour signatures).
- **Live hearing (`hearing_eval`)**: speaker ID **100.0%**, side accuracy **100.0%**, mean bearing error **0.78 deg**, mean distance error **0.056**, speech vs noise **100.0%**.
- **Unified embodiment loop (`EmbodimentLoop` + live `talk.py`)**: deterministic & threaded concurrency tests confirm touch mid-sentence registers and reacts inline, sound during vision redirects gaze and interrupts speech naturally, interoception/body state changes speech modulation, bound episodes recall cross-modally, and the live UI serves `/live`, `/touch`, and `/sound` alongside the 2.5D SVG view.
- **Theory of mind (`tom_eval`)**: **20/20 (100.0%)** across first-order false belief, second-order belief, deception vs honest-mistake detection, and perspective-taking planning.
- **Sleep consolidation (`sleep_consolidation_eval`)**: next-day recall **0.838 -> 1.000 (+0.162)**, speech loss **5.782 -> 3.616 (-2.165)**, forgetting curve measured across days 1/3/7/14, **0 dream leaks**.
- **Autobiography grounding (`verify_grounding`)**: **grounded=True** (0 ungrounded mentions, 0 leaks) replaying recorded weekly triggers and autobiography chapters.
- **Relationships (`relationship_eval` & 90d proof)**: 6/6 distinct profiles, responses, and trajectories across Mira, Sol, Pia, Jun, Ivo, Uma; non-saturating trust cap (**max 0.866 < 1.0**); 90d final trust ranges from -0.02 (Uma, guarded) to 0.84 (Pia, confidant).
- **Reedwick (`reedwick_eval`)**: 8 places, 5 people, symmetric geography, route learning (2 steps), lost-and-recover (2 steps), **0 leaks**.
- **Caregiver tools (`observe.py`, `voice.py`, `talk.py`, `cli.py`, `longitudinal.py`)**: read-only `/observe` produces zero state mutation, `--admin` gates destructive resets/rollbacks/edits (with meta-leak rejection), and optional offline TTS (`piper` / `say` / `espeak-ng`) and STT (`whisper-cli` / `whisper.cpp`) degrade cleanly to text when binaries are absent.

## Honest limitations & cuts

1. **Raw byte-BPE free-generation QA (`evaluate.sample`) remains 0/36.** While nightly BPE probe PPL stays at 15.335 (30d) / 15.668 (90d) and the new Pillar 1 unified memory-conditioned LM (`Hippocampus` + `unified_lm_eval`) achieves **0% -> 100%** free-gen QA with probe loss dropping `5.633 -> 4.589`, unassisted `temperature=1.0` byte-level continuation from the ~95K-param CPU model still does not answer open-ended autobiographical prompts without retrieval/memory conditioning. Both numbers are reported separately.
2. **Without-retrieval word decoder QA is 20% (name only).** Episodic facts (`where`, `feel`, `need`, `remember`) come from episodic retrieval conditioning; without retrieval only Alice's invariant name is produced reliably.
3. **MLX acceleration is optional and unexercised in this environment.** `slm/backend.py` cleanly detects MLX when installed, but this reference environment has `mlx_available=False` and runs the deterministic NumPy backend (`numpy=2.5.5`).
4. **Long 90-day proof uses the deterministic hourly movement policy.** The live millisecond `EmbodimentLoop` and learned vision/hearing streams are verified in dedicated concurrency tests, `talk.py --live`, and `field_report.py` rather than running 2,160 hours at 10ms ticks.
5. **No git tag created.** Ready for Viraj to tag `v3.0.0` when desired.

## Tag preparation (optional)

```sh
git checkout main && git pull
git tag -a v3.0.0 -m "Alice 3.0.0: unified memory-conditioned LM, live 2.5D embodiment, learned cognition, evolving village and continuous life"
```
