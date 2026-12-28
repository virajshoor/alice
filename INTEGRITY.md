# World integrity • review for Viraj

The reference is main at 48b4ea9. The old release measurements remain in RELEASE.md.
Run from the repository root on Python 3.12.14 and NumPy 2.3.5.

```
export OPENBLAS_NUM_THREADS=1
python -m unittest discover tests
PYTHONPATH=src python -m alice.proof
sha256sum -c SHA256SUMS
```

The proof overwrites PROOF.md, PROOF90.md, proof.json and proof90.json.
Compare all four with a second run using cmp. The JSON days array for
30 days also matches the first 30 entries of the longer run.

| Strict script | Main 90 days | Branch 30 days | Branch 90 days |
|---|---:|---:|---:|
| Probe perplexity | 17.943 | 18.024 | 19.218 |
| Refusals with generation bypass | 90/90 | 30/30 | 90/90 |
| Gracious / incidents / repairs | 84/29/29 | 8/6/3 | 35/24/24 |
| Raw life QA | 0/36 | 0/24 | 0/36 |
| Scripted belief trials | 6/6 | 6/6 | 6/6 |
| Checked hours | — | 720 | 2160 |
| Flagged terms / contradictions | — | 0/0 | 0/0 |

Perplexity worsened. The revised routes changed contact opportunities and
the texts used during sleep. The fall in incident count accompanies fewer
exchanges overall. It cannot establish improved manners. Stage gates,
trust gains and feedback weights stayed unchanged. Promotions occurred on
days 7, 21 and 49. Reedwick travel occupied days 51–53. All four tasks
remain scripted. Immediate action explanations matched 1293 of 1307 scored
effects. There is no evidence of fluent speech or subjective experience.

## What was checked

The integrity section in both reports contains the stage samples and
failures. audit.py observes the live proof stream including the eight
sleep hours. It checks clocks, legal resident steps, repeatable weather,
season boundaries, expiry, production time, duplicate ownership, body
movement and agreement between the journey and the mind. It does not
deduce consistency from arbitrary natural language. The weather check
compares a fresh instance at the same seed and hour. Reedwick remains a
linear itinerary. Ask “What happened before I was born?” for local history.

The scanner counts string visits, including repeats. It covers the script's
views, action feedback, dialogue replies, experiences, curriculum, exchanges,
questions, journals, dreams, explanations and origin samples. Private
operator measurements and raw evaluation prompts stay outside the story.
village.py screens known terms at the conversation and memory boundaries.
A blocked line becomes “I couldn't make out those words.” Commands still
count toward pressure. The word list can miss paraphrases, obfuscation and
other languages. Existing legacy memories are not rewritten. The replay
filter excludes flagged lines. The origin comes from authored templates
and the self-description. No claim of a universal semantic guarantee follows.

## Continuity

Use one private state path and one writer. Keep the primary, .latest and
.previous files together. The CLI commits before displaying a result.
Life.save writes a revision and SHA-256 checksum, flushes the file and
directory, then refreshes the primary after committing .latest. On restart
that mirror repairs a stale, missing or damaged primary. A damaged mirror
stops loading. A previous revision alone never triggers automatic rollback.
The first previous copy of a legacy save retains its old format.

Checksums detect accidental corruption. They provide no authentication or
encryption. A different empty path or loss of all copies starts a new life.
Trusted Python callers can still use Conversation.reset for scheduled
sessions. The CLI requires --admin and warns before allowing /reset.
There are no CLI memory editing or rollback commands. Direct file access
remains privileged. The older mind-only persistence API lacks world recovery.
Tests simulate interrupted writes and corruption, not physical power loss.

## Next three checks

1. Repeat the strict and ordinary scripts over several seeds and compare contact rates.
2. Investigate the higher validation loss using held-out prompts before changing gates.
3. Exercise interrupted saves at every file operation and test legacy migration on private copies.
