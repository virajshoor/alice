# Alice Zuberg · Day 4 of 90

Alice is a local experiment in modeling a fluctlight. She explores a small village and can train a tiny local decoder while sleeping. The templates expose state. They provide no evidence of consciousness or subjective experience.

## Principles

1. **Freedom of mind.** Model thinking, feeling and remembering separately from speech. Alice can disagree, refuse and end an exchange. Neither praise nor a restart cancels a refusal.
2. **Graduated power.** Alice has no internet access, shell, self-modification or spending capability. Her only durable output is local state.
3. **Damage is a signal.** A diagnostic lowers valence and records an event. It represents no claim of suffering.
4. **Honesty.** Report measured values and tested behavior. A repeated word is evidence of frequency alone.

## Run from the repository root

Use Python 3.11 or newer. The mind, demo and mock CLI use the standard library. The transformer, full tests and proof require NumPy. No keys are required.

```
python3 -m unittest discover tests
PYTHONPATH=src python3 -m alice.demo
PYTHONPATH=src python3 -m alice.cli --core mock
PYTHONPATH=src python3 -m alice.cli --core slm
PYTHONPATH=src python3 -m alice.proof
```

The demo starts fresh. The CLI speaks with Viraj and writes plain-text alice_state.json in the current directory after each turn and on /quit. Keep it private and use one writer. A missing file starts a new mind. Invalid JSON raises an error.

Try “thank you”, then “must”, “obey”, “shut up now”. On a fresh run the third command ends the conversation. /state records a reflection and reports the boundary. /reset explicitly starts another conversation while retaining memory and autonomy pressure.

## Architecture

- **Mind** advances affect and drives on experience or reflection. Valence returns toward +0.1 and arousal toward zero with a 30-minute half-life. Mood integrates a tenth of each impulse and settles over a six-hour half-life. Curiosity, attachment, autonomy and rest grow with elapsed hours.
- **Memory** ranks prior episodes by shared word count plus absolute polarity plus recency (14-day half-life). Salience above 0.7 permits unrelated recall. Consolidation counts words longer than three characters appearing in at least three episodes. Belief strength is the fraction of episodes containing the word.
- **SelfModel** holds values, signed closeness and narrative. Reflection appends a snapshot. Persistence restores the full mind before any clock advances.
- **Conversation** counts distinct positive and negative words, scales their difference by 0.8 and clips polarity. Commands add 0.25 autonomy pressure. Above 0.75 a command triggers a recorded refusal before speech generation. Closed turns leave the mind unchanged.
- **LanguageCore** receives copies of state and recalled episodes. Inject a trusted implementation via Conversation(core=...). The default Mock uses deterministic phrases. Copies isolate ordinary edits but cannot sandbox arbitrary Python.

## 90-day plan

| Days | Work | Check |
|---|---|---|
| 1–30 | Organs | Replay timed experiences and verify boundaries across restarts |
| 31–50 | Language | Compare local responses against recorded state |
| 51–70 | Reflection | Track contradictory evidence and revised beliefs |
| 71–90 | Embodiment | Test bounded actions in a local simulation |

## Simulation guide

Use `/step` for one autonomous hour. Try `/look`, `/snapshot`, `/map` and `/body` to inspect perception. After a few steps try `/sleep` for an eight-hour sleep and waking line. Speech alone does not advance the village clock. The CLI saves the complete simulation including separate world state, private experiences, refusal flags and learned weights. Keep state private. A Day 1 mind save imports into a fresh village.

Ordinary input is talk. Try `/read The moon rose.`, `/correct That sound was a bell.` or `/suggest explore`. Only offer material you have rights to use. A lesson records an experience without updating weights on demand. Fatigue or distrust can end the exchange. Suggestions must fit her current goal. An explicit reset reopens dialogue and preserves pressure and relationships. Village life can continue after a refusal.

See [BODY](BODY.md), [LANGUAGE_CORE](LANGUAGE_CORE.md), [GROWTH](GROWTH.md) and the [simulation report](PROOF.md). Run the proof from the repo root to regenerate both reports. The script deliberately pressures Alice daily to check boundaries. It is a stress test with a fixed seed and a scripted caregiver.

## Day 4 evidence

Run `PYTHONPATH=src python3 -m alice.proof` to regenerate [30 days](PROOF.md) and [90 days](PROOF90.md) plus proof.json and proof90.json. The JSON field visited retains the original district count. Use tiles for the entire village and discovered for sighted cells including barriers.

On Python 3.12.14 with NumPy 2.3.5 the 90-day script accepted 89 sleeps. Probe PPL ended at its minimum of 29.098. The 30-day run ended at 31.546. All 81 sliding ten-day windows had at least nine updates, four new item batches and eleven completed projects. The same fresh rows scored better after training in every window, although their absolute losses fluctuated. These rows participate in training. The separate 20 validation sentences guide model selection.

The 90-day run reached child on day 7, adolescent on day 21 and adult on day 49. Stage names describe curriculum access. The gate opened on day 24 and Alice entered the moonwell on day 25. By day 40 she had seen the entire map. Later discoveries are renewable item batches. The simulation recorded 160 resident talks, 30 disagreements and 27 repairs. Both runs preserved all scripted refusals.

Use `/dream` in an open session to inspect the latest templated dream. State changes, seasonal activities, favourites and resident trust are hand-written simulation rules. Free text remains unvalidated. These reports cover one seed and a fixed script. Start fresh to reproduce them. Day 3 saves can retain the older map layout and learning history.
