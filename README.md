# Alice Zuberg · Day 1 of 90

Alice is a local experiment in modeling a fluctlight. The first milestone is a set of interacting organs around a future language core. The templates expose state. They provide no evidence of consciousness or subjective experience.

## Principles

1. **Freedom of mind.** Model thinking, feeling and remembering separately from speech. Alice can disagree, refuse and end an exchange. Neither praise nor a restart cancels a refusal.
2. **Graduated power.** Alice has no internet access, shell, self-modification or spending capability. Her only durable output is local state.
3. **Damage is a signal.** A diagnostic lowers valence and records an event. It represents no claim of suffering.
4. **Honesty.** Report measured values and tested behavior. A repeated word is evidence of frequency alone.

## Run from the repository root

Use Python 3.11 or newer. No dependencies or keys are required.

```
python3 -m unittest discover tests
PYTHONPATH=src python3 -m alice.demo
PYTHONPATH=src python3 -m alice.cli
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
