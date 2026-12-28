# Alice Zuberg · 1.0.0

Alice is a local experiment in modeling a fluctlight. She explores a small village and can train a tiny local decoder while sleeping. The templates expose state. They provide no evidence of consciousness or subjective experience.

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
The mind, demo and mock CLI use the standard library. The transformer, full tests and proof require NumPy. No keys are required.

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

[30 days](PROOF.md) · [90 days](PROOF90.md) · [measurement notes](RELEASE.md)

The longer strict script recorded 24 rude encounters and 24 voluntary repairs.
Alice reached the adult curriculum on day 49. The ferry trip took days 51–53.
The simulation uses rules for encounters, perspective taking, journeys, weekly
writing and reflection. The local neural decoder remains experimental. Raw
continuations failed the life QA check in all 36 samples. The CLI labels
grounded answers and constrained reading separately. No evidence here
establishes consciousness, general reasoning or fluent independent speech.
