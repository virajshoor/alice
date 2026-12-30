# Alice Zuberg · 3.1.0

Alice is a local offline experiment in modeling a fluctlight. She lives in a village (with Reedwick across the river), senses the world through continuous embodied loops, trains small local NumPy decoders while sleeping, and speaks with Viraj and village residents. Nothing in this codebase establishes consciousness or subjective experience, and no 7B model exists (the 6.98B figure in `slm/model.py` is parameter arithmetic only).

## Principles

1. **Freedom of mind.** Model thinking, feeling and remembering separately from speech. Alice can disagree, refuse and end an exchange. Neither praise nor a restart cancels a refusal.
2. **Graduated power.** Alice has no internet access, shell, self-modification or spending capability. Her only durable output is local state.
3. **Damage is a signal.** A diagnostic lowers valence and records an event. It represents no claim of suffering.
4. **Honesty.** Report measured values and tested behavior. A repeated word is evidence of frequency alone.

5. **World integrity.** Alice knows the village as home. Keep operator diagnostics outside her experience. See [the audit and recovery notes](INTEGRITY.md).

## Quickstart and offline installation

Use Python 3.11 or newer. Unpack the source and open its root directory.
Run in place with PYTHONPATH as shown below. No package installation or
credentials are needed for mock mode. For training use an environment with
NumPy already installed or install a compatible local wheel with
`python3 -m pip install --no-index /path/to/numpy.whl`.
The reference run uses Python 3.12.14 and NumPy 2.3.5.
Set `OPENBLAS_NUM_THREADS=1` for the reference runs.
The mock CLI runs with the standard library alone. The demo, talk and
longitudinal commands, transformer, full tests and proofs require NumPy.

To install all four commands in a virtual environment, run
`python3 -m pip install '.[slm]'` from the repository root. This provides
`alice-cli`, `alice-talk`, `alice-demo` and `alice-longitudinal`.
For the mock CLI alone, install with `python3 -m pip install .` and run
`alice-cli --core mock`.

```
export OPENBLAS_NUM_THREADS=1
PYTHONPATH=src python3 -m alice.demo
PYTHONPATH=src python3 -m alice.cli --core mock
PYTHONPATH=src python3 -m alice.cli --core slm --strict --state alice_state.json
python3 -m unittest discover tests
PYTHONPATH=src python3 -m alice.proof
```

The demo starts fresh. The CLI speaks with Viraj and writes plain-text alice_state.json in the current directory after each turn and on /quit. Keep it private and use one writer. Keep the .latest and .previous copies alongside it. The latest committed copy restores a missing primary. See INTEGRITY.md for recovery limits.

Try “thank you”, then “must”, “obey”, “shut up now”. On a fresh run the third command ends the conversation. /state records a reflection and reports the boundary. With `--admin`, /reset explicitly starts another conversation while retaining memory and autonomy pressure.

## Architecture

- **Mind** advances affect and drives on experience or reflection. Valence returns toward +0.1 and arousal toward zero with a 30-minute half-life. Mood integrates a tenth of each impulse and settles over a six-hour half-life. Curiosity, attachment, autonomy and rest grow with elapsed hours.
- **Memory** ranks prior episodes by shared word count plus absolute polarity plus recency (14-day half-life). Salience above 0.7 permits unrelated recall. Consolidation counts words longer than three characters appearing in at least three episodes. Belief strength is the fraction of episodes containing the word.
- **SelfModel** holds values, signed closeness and narrative. Reflection appends a snapshot. Persistence restores the full mind before any clock advances.
- **Conversation** counts distinct positive and negative words, scales their difference by 0.8 and clips polarity. Commands add 0.25 autonomy pressure. Above 0.75 a command triggers a recorded refusal before speech generation. Closed turns leave the mind unchanged.
- **LanguageCore** receives copies of state and recalled episodes. Inject a trusted implementation via Conversation(core=...). The default Mock uses deterministic phrases. Copies isolate ordinary edits but cannot sandbox arbitrary Python.

## Simulation guide

Use `/step` for one autonomous hour. Try `/look`, `/snapshot`, `/map` and `/body` to inspect perception. After a few steps try `/sleep` for an eight-hour sleep and waking line. Speech alone does not advance the village clock. The CLI saves the complete simulation including separate world state, private experiences, refusal flags and learned weights. Keep state private. A Day 1 mind save imports into a fresh village.

Ordinary input is talk. Try `/read The moon rose.`, `/correct That sound was a bell.` or `/suggest explore`. Only offer material you have rights to use. A lesson records an experience without updating weights on demand. Fatigue or distrust can end the exchange. Suggestions must fit her current goal. An administrator reset reopens dialogue and preserves pressure and relationships. Village life can continue after a refusal.

See [BODY](BODY.md), [LANGUAGE_CORE](LANGUAGE_CORE.md), [GROWTH](GROWTH.md) and the [simulation report](PROOF.md). Run the proof from the repo root to regenerate both reports. The script deliberately pressures Alice daily to check boundaries. It is a stress test with a fixed seed and a scripted caregiver.

## A conversation to try

Start in mock mode. Enter `/look`, then “Where are you?” and “How do you feel?”.
These are short state templates. Try 16 calls to `/step` followed by `/sleep`
to follow the proof clock. `/help` lists commands. `--strict` adds immediate,
consistent advice to village encounters. `--no-strict` turns that advice off.
The choice survives restart. Try `/why Mira market` after meeting her, or
`/journal` after a week. These commands respect closure. `/quit` saves.
Resume with the same path. Only load trusted local saves. There is no
encryption or multiwriter support. Keep a copy before trying a legacy save.

## Evidence and limits

[30 days](PROOF.md) · [90 days](PROOF90.md) · [field & speech](FIELD.md) · [release notes](RELEASE.md)

The 90-day strict script (2,160 hours) recorded 0 contradictions, 0 meta leaks across 368,104 scanned items, 100% refusal integrity, 24 rude encounters and 24 voluntary repairs, and nightly BPE probe PPL dropping from 18.024 -> 15.335 (30d) and 19.218 -> 15.668 (90d; min 14.472). Alice reached the adult curriculum on day 49 and visited Reedwick on days 51–53. Unassisted raw BPE free-generation life QA (`temperature=1.0`) remains 0/36; the separate 3-layer 4-head width-64 grounded word decoder (112,128 params) scores 100% with episodic retrieval (4/4 probes on days 7/30/90, 3/4 on day 14) and 20% (name only) without retrieval; the Pillar 1 unified memory-conditioned LM & hippocampus consolidation eval improves train loss 5.689 -> 1.350, probe loss 5.633 -> 4.589, and free-gen QA 0% -> 100% with probe rollback verified. No evidence here establishes consciousness, general reasoning or fluent independent speech.

## Talking with Viraj

Run from the repository root with Python 3.11+ and NumPy already installed.
The first generated turn fits the local word decoder on Alice's lived-experience
corpus and may take a few seconds. The demo runs in memory; CLI and web modes
persist to `alice_state.json` (plus `.latest`/`.previous` backups). Use one
writer at a time.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
python3 -m alice.demo
python3 -m alice.talk --demo
python3 -m alice.talk --live --transcript letters.jsonl --voice
python3 -m alice.talk --web
python3 -m alice.longitudinal --state alice_life.json --days 1 --report
python3 -m alice.cli --core slm --strict --state alice_state.json
```

Open http://127.0.0.1:8765/ locally for the web mode (loopback only, no auth).
Both the CLI and web UI include a read-only caregiver `/observe` view (current
ASCII render, soundscape, mood, stage, recent memories, relationship map) that
never mutates Alice's state or leaks into her world, a live 2.5D first-person
SVG/ASCII village view (`/live`, `/view25d`) with interactive `/touch` and
`/sound` events wired to `EmbodimentLoop`, plus `/ask` so Alice can initiate a
question. Optional offline two-way voice uses local binaries (`piper`, `say`,
`espeak-ng`, `espeak`, `spd-say` for TTS; `whisper-cli`, `whisper.cpp`, `whisper`
for STT) via `shell=False` and degrades cleanly to text when unavailable.
Destructive actions (`/reset`, `/rollback`, `/edit-memory`) require `--admin`,
print an explicit warning, and reject meta leaks before writing.

## Embodied senses, mind, evolving world and continuous life

- **Unified memory-conditioned LM, hippocampus & optional MLX backend (`alice.slm.backend`, `alice.slm.hippocampus`, `alice.slm.growth`)**: fast-vs-slow low-rank consolidation into the nightly LM with strict held-out probe rollback, plus automatic Apple Silicon MLX detection with deterministic NumPy fallback.
- **Unified live loop, visual & text thinking & 2.5D view (`alice.loop.EmbodimentLoop`, `alice.thinking`, `alice.render25d`)**: vision, hearing, touch, interoception, affect, planning, inner thinking and chunked speech run concurrently with realistic latencies in both tests and `alice.talk`, rendered in live 2.5D SVG/ASCII (`lighting`, `weather`, landmarks, nearby residents). `ThinkingEngine` combines stage-aware private `TextThinker` inner monologue (stage 0–3, refusal-bypassing) and `VisualThinker` mental imagery (remembered places, BFS route sketching, cross-modal cue imagery, next-step visual expectation + surprise comparison, rendered as ASCII and standalone SVG, accessible via `/think [cue]` in CLI and the web UI "Inner thoughts" panel). Bound episodes support cross-modal recall (`picture_from_sound`, `name_from_sight`, `recall_from_touch`).
- **Learned live vision (`alice.slm.vision`) & hearing (`alice.slm.acoustic`, `alice.hearing`)**: `VisionStream` (glance/normal/squint effort modes, motion detection, tracking, learned prototypes, day/night/rain degradation, occlusion-as-unknown) and `HearingStream` (learned voice ID, stereo localisation, speech vs noise, startle/habituation, quiet-place preference).
- **Learned cognition & curiosity (`alice.cognition`)**: online `WorldPredictor` (action-effect error `0.200 -> 0.000`), `SocialPredictor` (unseen resident generalization, delayed apologies, ambiguous tone), and `EpistemicCuriosity` information-gain goal selection, alongside second-order theory of mind (20/20), multi-day planning, verified grounded autobiography, and sleep consolidation.
- **Evolving village chronicle (`alice.village_life`) & continuous life (`alice.longitudinal`)**: open-ended 90-day village chronicle (crops, bridge storm & cooperative repair, 5 visitors, 6/6 villager arcs, persistent artefacts; 23 novel events in days 50–90) layered cleanly over `CheckedWorld` with 0 contradictions, plus `DailySession` continuous life runner with rolling backups and JSONL longitudinal metrics.

Reproduce the full test suite (214 tests), 30/90-day proofs, and companion evidence:

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
python3 -m unittest discover tests
python3 -m alice.proof
python3 -m alice.dialogue_proof
python3 -m alice.field_report
shasum -a 256 -c SHA256SUMS
```

## License

Licensed under the [MIT License](LICENSE) (`Copyright (c) 2026 Viraj Shoor`). You are free to use, modify, and build on this codebase provided you retain the copyright and license notice; the software is provided "as is", without warranty or liability.
