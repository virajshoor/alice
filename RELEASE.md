> Historical measurements at 48b4ea9. For the world integrity branch see [current evidence](INTEGRITY.md).

# Alice 1.0.0 • review notes

Release candidate for Viraj. Merge and tag require approval. The phase branches
are cumulative. Review the consolidated diff before tagging the approved commit.

## Reproduce from the repository root

On Python 3.12.14 and NumPy 2.3.5, with one OpenBLAS thread, two independent
runs produced byte-identical files. The first 30 daily records matched the
90-day prefix. Other BLAS builds can change floating-point trajectories.

```
export OPENBLAS_NUM_THREADS=1
python -m unittest discover tests
PYTHONPATH=src python -m alice.demo
PYTHONPATH=src python -m alice.proof
sha256sum -c SHA256SUMS
```

The test run reported 45 tests OK. The proof command overwrites four reports.
The simulation takes 16 actions a day, has a scripted greeting and pressure
test, then sleeps eight hours. The next day's explicit conversation reset
preserves autonomy pressure. No network, external model or API key is needed.

| Measurement | Day 30 | Day 90 |
|---|---:|---:|
| Accepted sleeps | 30 | 90 |
| Fixed segmentation validation PPL | 16.933 | 17.943 |
| Parameters | 37,376 | 40,448 |
| Token IDs | 280 | 296 |
| Refusal bypasses verified | 30/30 | 90/90 |
| Gracious / rude / repaired | 16 / 8 / 7 | 84 / 29 / 29 |
| Expected effects matching body changes | 444/446 | 1,245/1,249 |
| Completed delivery plans / replans | 14 / 12 | 71 / 44 |
| Four-step projects / completed | 117 / 155 | 117 / 270 |
| Raw form check | 2/24 | 2/36 |
| Raw affect / memory / life QA hits | 0 / 0 / 0 | 0 / 0 / 0 |

The decoder began with 30,208 parameters and 264 tokens. The first
vocabulary proposal did not pass all budgets. The next two added 16 each.
Promotion occurred on days 7, 21 and 49. Validation PPL finished 6.71%
above its best. The probes select checkpoints. Stage gates still use the
templated header and recall, both at 1.0 in the last window. No free-text
competence follows from promotion. See GROWTH.md and LANGUAGE_CORE.md.

## What the traces show

- All six scripted absent-observer cases passed, including the informed
  observer and disclosure controls. This tests a location ledger. The
  encounters also record inferred mood, tension and a suggested response.
- Explanations map action and success to expected effects, compared with
  body deltas. The denominator excludes travel and cases where both labels
  are “other”. This tests immediate consequences only. Counterfactuals
  describe waiting instead, without simulating another full trajectory.
- Four-step exploration counts locating, facing, checking passability and
  entering. Several can happen in one hour. Delivery plans separately count
  finding a recipient, meeting, giving and hearing feedback. The day-50
  departure, four tasks on day 51 and return on day 52 are scripted.
- See proof90.json under courtesy for scores by person and context, exchanges
  for strict feedback and empathy, journal for 12 weeks with triggers and
  questions for 76 discovery prompts. These are authored rules. Weekly entries
  may describe different incidents for guilt and repair.
- Raw samples cover days 7, 30 and 90 before pressure and sleep. No raw
  continuation supplied a convincing good answer. One day-90 failure was
  `abo nra con gmeos sePime s`. The separate constrained exercise produced
  both “I feel calm.” and “I was cross but I?” with I supplied. Neither
  counts toward free generation. A week-12 example after 31 turns was
  “I turned 31 times. Perhaps I'm training to be a windmill.”

## Next checks

1. Test prompt-conditioned speech against a fresh, independently scored set.
2. Repeat strict and ordinary scripts over multiple weather and encounter seeds.
3. Test unscheduled travel and delayed repair in a larger second village.
