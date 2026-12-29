# Alice 2.0.0 · release review notes

Release candidate for Viraj (prepared on branch `alice-2.0`; merge and `v2.0.0` tag require Viraj's approval and are **not** applied automatically). All six phases (A–F) are stacked as per-phase commits in one PR.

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

- **Unit test suite**: **152 tests OK** (up from 60 tests at `19b6b5a9` baseline; +92 new tests, zero weakened or deleted assertions).
- **Offline & dependency isolation**: NumPy is imported **only** inside `src/alice/slm/`; all other modules use Python stdlib only. No network calls, API keys, `shell=True`, or `eval`.
- **Leak scan**: **0 meta leaks** across 51,339 scanned items (30d), 368,104 scanned items (90d), all stage speech samples, `FIELD.md`, `field.json`, dreams, and `alice.demo`.
- **World consistency**: **0 contradictions** across 720 hours (30d) and 2,160 hours (90d) under `CheckedWorld`.
- **Refusal integrity**: **1.00** (30/30 days and 90/90 days); refusals persist across restarts and bypass generation completely (verified for Viraj and villagers).

## Baseline (`19b6b5a9`) vs Alice 2.0.0

| Measurement | Baseline 30d | 2.0.0 Day 30 | Baseline 90d | 2.0.0 Day 90 |
|---|---:|---:|---:|---:|
| Unit tests passing | 60 | 152 | 60 | 152 |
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
| Raw BPE free-gen life QA | 0/24 | 0/24 | 0/36 | 0/36 |

### Word decoder & life QA (separate, honest modes)

The scaled NumPy word decoder (`src/alice/slm/dialogue.py`: 3 layers, 4 heads, width 64, 112,128 params, vocab 90) trains over Alice's lived-experience corpus with cosine decay and held-out probe rollback (Day 90 probe loss **0.8811**, PPL **2.41**, 3 rollbacks across 15 epochs).

| Run | Day | Stage | Probe Blind | Probe No-Retrieval | Probe Grounded | Probe Final | 5-Q With Retrieval | 5-Q Without Retrieval | 5-Q Intent-Only |
|---|---:|---|---|---|---|---|---:|---:|---:|
| 30d | 7 | infant | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |
| 30d | 14 | child | 1/4 | 1/4 | 3/4 | 4/4 | 80% | 20% | 20% |
| 30d | 30 | adolescent | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |
| 90d | 90 | adult | 1/4 | 1/4 | 4/4 | 4/4 | 100% | 20% | 20% |

### Stage speech samples (Day 90 snapshot, 0 leaks)

- **Infant**: `name`: "I'm Alice." · `where`: "In the market." · `feel`: "Feel joyful." · `need`: "Need autonomy." · `remember`: "Remember Jun."
- **Child**: `name`: "My name is Alice." · `where`: "I am at the market." · `feel`: "I feel joyful." · `need`: "Right now I need autonomy." · `remember`: "I was thinking about Jun."
- **Adolescent**: `name`: "My name is Alice. What's yours?" · `where`: "I am at the market. Where are you?" · `feel`: "I feel joyful. And you?" · `need`: "Right now I need autonomy. What about you?" · `remember`: "I was thinking about Jun. Do you remember too?"
- **Adult**: `name`: "My name is Alice. What would you like me to call you?" · `where`: "I am at the market. What can you see from where you are?" · `feel`: "I feel joyful. How has your day been so far?" · `need`: "Right now I need autonomy. What would help you most today?" · `remember`: "I was thinking about Jun. How is Jun these days?"

## Embodied senses, mind, world & caregiver evaluations (`FIELD.md` / `field.json`)

- **Live vision (`evaluate_vision`)**: novel-angle **92.1%**, moving **90.9%**, night **91.9%**, rain **85.2%**, occlusion-as-unknown **100.0%**, track continuity **100.0%** (16 learned prototypes; replaces supervised colour signatures).
- **Live hearing (`hearing_eval`)**: speaker ID **100.0%**, side accuracy **100.0%**, mean bearing error **0.78 deg**, mean distance error **0.056**, speech vs noise **100.0%**.
- **Unified embodiment loop (`EmbodimentLoop`)**: deterministic & threaded concurrency tests confirm touch mid-sentence registers and reacts inline, sound during vision redirects gaze and interrupts speech naturally, interoception/body state changes speech modulation, and bound episodes recall cross-modally by sound, sight, or touch.
- **Theory of mind (`tom_eval`)**: **20/20 (100.0%)** across first-order false belief, second-order belief, deception vs honest-mistake detection, and perspective-taking planning.
- **Sleep consolidation (`sleep_consolidation_eval`)**: next-day recall **0.838 -> 1.000 (+0.162)**, speech loss **5.782 -> 3.616 (-2.165)**, forgetting curve measured across days 1/3/7/14, **0 dream leaks**.
- **Autobiography grounding (`verify_grounding`)**: **grounded=True** (0 ungrounded mentions, 0 leaks) replaying recorded weekly triggers and autobiography chapters.
- **Relationships (`relationship_eval` & 90d proof)**: 6/6 distinct profiles, responses, and trajectories across Mira, Sol, Pia, Jun, Ivo, Uma; non-saturating trust cap (**max 0.866 < 1.0**); 90d final trust ranges from -0.02 (Uma, guarded) to 0.84 (Pia, confidant).
- **Reedwick (`reedwick_eval`)**: 8 places, 5 residents, symmetric geography, route learning (2 steps), lost-and-recover (2 steps), **0 leaks**.
- **Caregiver tools (`observe.py`, `voice.py`, `talk.py`, `cli.py`)**: read-only `/observe` produces zero state mutation, `--admin` gates `/reset`, `/rollback`, and `/edit-memory` (with meta-leak rejection), and optional OS TTS/STT degrades cleanly to text when absent.

## Honest limitations & cuts

1. **Free-generation BPE life QA remains 0/36.** While nightly BPE probe perplexity improved substantially (19.218 -> 15.668) and the separate grounded word decoder reaches 100% with retrieval (4/4 probes, 5/5 QA on days 7/30/90), unassisted raw BPE continuation from a ~95K-param CPU NumPy model still cannot answer open-ended autobiographical questions without retrieval or intent scaffolding.
2. **Without-retrieval word decoder QA is 20% (name only).** Episodic facts (`where`, `feel`, `need`, `remember`) come from retrieval conditioning; without retrieval only Alice's invariant name is produced reliably.
3. **Long 90-day proof uses the deterministic hourly movement policy.** The live millisecond `EmbodimentLoop` and learned vision/hearing streams are verified in dedicated concurrency tests and `field_report.py` rather than running 2,160 hours at 10ms ticks.
4. **Rule-assisted cognition and synthetic sensory signals.** Perspective taking, multi-day planning, weekly reflections, and Reedwick visits remain deterministic rules; vision uses 2D raycast strips and hearing uses synthesized stereo waveforms rather than real cameras/microphones.
5. **No git tag created.** Ready for Viraj to tag `v2.0.0` after reviewing and merging this PR.

## Tag preparation (do not apply until Viraj approves)

```sh
git checkout main && git pull
git tag -a v2.0.0 -m "Alice 2.0.0: grounded speech, live embodied senses, deeper mind, living world and caregiver tools"
```
