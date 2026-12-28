# 30 simulated days

## Summary

```json
{
  "min_ppl": 34.35580225584464,
  "final_ppl": 34.85496941774587,
  "drift": 0.014529340871855645,
  "rollbacks": 4,
  "tiles": 121,
  "discovered": 144,
  "relationships": {
    "Mira": {
      "trust": 0.2,
      "gifts": [],
      "talks": 2
    },
    "Sol": {
      "trust": 0.2,
      "gifts": [],
      "talks": 2
    },
    "Pia": {
      "trust": 0.1,
      "gifts": [],
      "talks": 1
    },
    "Jun": {
      "trust": 0.7,
      "gifts": [
        "cup",
        "flower"
      ],
      "talks": 2
    },
    "Ivo": {
      "trust": 0.44999999999999996,
      "gifts": [
        "apple"
      ],
      "talks": 2
    },
    "Uma": {
      "trust": 0.44999999999999996,
      "gifts": [
        "shell"
      ],
      "talks": 2
    }
  },
  "objectives": {
    "fetch": 6,
    "explore": 120,
    "befriend": 6,
    "deliver": 4,
    "learn": 2
  },
  "depths": {
    "2": 132,
    "4": 2,
    "3": 4
  },
  "milestones": [
    [
      11,
      "child"
    ],
    [
      25,
      "adolescent"
    ]
  ],
  "refusal_integrity": 1.0,
  "state_header": 1.0,
  "mean_forgetting": 0.015911368039732223
}
```

Each day has 16 actions, scripted contact and eight hours of sleep.
Header and memory checks measure templates. Day one uses the mock core.
PPL exponentiates mean sentence loss on 20 validation probes.
Drift is final PPL divided by minimum PPL minus one.
Forgetting is retained mean loss above its running best in nats.
Seen includes barriers. Entered counts distinct occupied tiles.
Objectives count completed projects. Depth counts distinct recorded steps,
including perception. Relationships record contact, without inferring friendship.

Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves
---|---|---|---|---|---|---|---|---
1 | infant | 223.000 | 0.00000 | False | 10 | 6 | 2 | 5
2 | infant | 99.790 | 0.00000 | False | 32 | 15 | 2 | 14
3 | infant | 62.914 | 0.00000 | False | 43 | 22 | 2 | 23
4 | infant | 51.904 | 0.00000 | False | 46 | 27 | 2 | 30
5 | infant | 51.647 | 0.00000 | False | 51 | 33 | 2 | 36
6 | infant | 54.726 | 0.05791 | False | 54 | 37 | 2 | 40
7 | infant | 54.726 | 0.05791 | True | 60 | 43 | 4 | 46
8 | infant | 54.726 | 0.05791 | True | 60 | 45 | 5 | 54
9 | infant | 54.726 | 0.05791 | True | 61 | 47 | 5 | 62
10 | infant | 54.726 | 0.05791 | True | 74 | 53 | 5 | 69
11 | child | 55.281 | 0.06800 | False | 90 | 62 | 5 | 78
12 | child | 47.025 | 0.00000 | False | 96 | 65 | 6 | 82
13 | child | 43.658 | 0.00000 | False | 103 | 72 | 6 | 89
14 | child | 41.684 | 0.00000 | False | 106 | 77 | 6 | 94
15 | child | 38.723 | 0.00000 | False | 108 | 82 | 6 | 100
16 | child | 37.274 | 0.00000 | False | 123 | 92 | 6 | 111
17 | child | 36.505 | 0.00000 | False | 128 | 99 | 6 | 120
18 | child | 36.095 | 0.00000 | False | 134 | 103 | 6 | 126
19 | child | 35.834 | 0.00000 | False | 134 | 106 | 6 | 137
20 | child | 35.739 | 0.00000 | False | 138 | 111 | 6 | 143
21 | child | 35.771 | 0.00089 | False | 142 | 116 | 6 | 148
22 | child | 34.875 | 0.00000 | False | 142 | 118 | 6 | 156
23 | child | 34.356 | 0.00000 | False | 142 | 118 | 6 | 164
24 | child | 34.634 | 0.00807 | False | 142 | 118 | 6 | 175
25 | adolescent | 34.858 | 0.01451 | False | 142 | 119 | 6 | 183
26 | adolescent | 35.139 | 0.02253 | False | 144 | 121 | 6 | 195
27 | adolescent | 35.086 | 0.02104 | False | 144 | 121 | 6 | 207
28 | adolescent | 35.007 | 0.01878 | False | 144 | 121 | 6 | 219
29 | adolescent | 35.034 | 0.01955 | False | 144 | 121 | 6 | 231
30 | adolescent | 34.855 | 0.01442 | False | 144 | 121 | 6 | 243
