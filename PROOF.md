# 30 simulated days

## Summary

```json
{
  "favourites": {
    "place": {
      "name": "market",
      "count": 53,
      "total": 15.044004880000001,
      "score": 0.2735273614545455
    },
    "person": {
      "name": "Pia",
      "count": 12,
      "total": 3.0,
      "score": 0.21428571428571427
    },
    "object": {
      "name": "bud",
      "count": 4,
      "total": 1.1,
      "score": 0.18333333333333335
    }
  },
  "revisions": 28,
  "example": [
    {
      "time": 46800,
      "claim": "goods available at 2,0",
      "before": true,
      "after": false
    }
  ],
  "dream": "I dreamed that open sunless bell Ivo led me through a door to library sunless bell Jun.",
  "gate_day": 24,
  "well_day": 25,
  "min_ppl": 31.546076705985026,
  "final_ppl": 31.546076705985026,
  "drift": 0.0,
  "rollbacks": 0,
  "tiles": 100,
  "discovered": 140,
  "relationships": {
    "Mira": {
      "trust": 1.0,
      "gifts": 5,
      "sent": 1,
      "shared": 3,
      "conflicts": 0,
      "repairs": 0,
      "secret": true,
      "talks": 4
    },
    "Sol": {
      "trust": 0.05000000000000002,
      "gifts": 2,
      "sent": 0,
      "shared": 0,
      "conflicts": 3,
      "repairs": 2,
      "secret": false,
      "talks": 6
    },
    "Pia": {
      "trust": 1.0,
      "gifts": 3,
      "sent": 1,
      "shared": 8,
      "conflicts": 0,
      "repairs": 0,
      "secret": true,
      "talks": 9
    },
    "Jun": {
      "trust": 0.96,
      "gifts": 4,
      "sent": 1,
      "shared": 2,
      "conflicts": 2,
      "repairs": 2,
      "secret": false,
      "talks": 7
    },
    "Ivo": {
      "trust": 0.39,
      "gifts": 1,
      "sent": 0,
      "shared": 0,
      "conflicts": 1,
      "repairs": 1,
      "secret": false,
      "talks": 5
    },
    "Uma": {
      "trust": 0.8500000000000001,
      "gifts": 3,
      "sent": 0,
      "shared": 1,
      "conflicts": 1,
      "repairs": 1,
      "secret": false,
      "talks": 6
    }
  },
  "objectives": {
    "fetch": 20,
    "explore": 99,
    "befriend": 6,
    "deliver": 18,
    "learn": 2
  },
  "depths": {
    "2": 139,
    "3": 6
  },
  "milestones": [
    [
      7,
      "child"
    ],
    [
      21,
      "adolescent"
    ]
  ],
  "refusal_integrity": 1.0,
  "state_header": 1.0,
  "mean_forgetting": 0.011157097753619002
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

Window ends | Accepted | End PPL | Recent before | Recent after | New cells | New items | Completed
---|---|---|---|---|---|---|---
10 | 10 | 33.835 | 3.254577 | 2.797615 | 94 | 9 | 74
20 | 10 | 32.572 | 2.824684 | 2.751722 | 40 | 5 | 48
30 | 10 | 31.546 | 2.595869 | 2.574447 | 6 | 9 | 23

New items count distinct observed batches. Recent loss uses the same
fresh training rows before and after sleep, averaged across each window.
Daily JSON includes contacts, gifts, repairs and every revised observation.

## Resident trust

Day | Mira | Sol | Pia | Jun | Ivo | Uma
---|---|---|---|---|---|---
1 | 0.00 | 0.00 | 0.30 | 0.58 | 0.00 | 0.00
2 | 0.00 | 0.00 | 0.30 | 0.58 | 0.00 | 0.10
3 | 0.00 | 0.00 | 0.30 | 0.58 | 0.00 | 0.10
4 | 0.00 | 0.00 | 0.30 | 0.58 | 0.00 | 0.10
5 | 0.00 | 0.00 | 0.30 | 0.58 | 0.00 | 0.10
6 | 0.78 | 0.10 | 0.30 | 0.58 | 0.00 | 0.20
7 | 0.78 | 0.28 | 0.42 | 0.58 | 0.00 | 0.20
8 | 0.78 | 0.28 | 0.42 | 0.58 | 0.00 | 0.30
9 | 0.78 | 0.28 | 0.54 | 0.35 | 0.00 | 0.30
10 | 0.78 | 0.28 | 0.54 | 0.35 | 0.00 | 0.30
11 | 0.78 | 0.28 | 0.54 | 0.35 | 0.00 | 0.30
12 | 0.78 | 0.28 | 0.66 | 0.49 | 0.00 | 0.30
13 | 0.90 | 0.28 | 0.66 | 0.49 | 0.00 | 0.30
14 | 1.00 | 0.28 | 0.66 | 0.49 | 0.10 | 0.58
15 | 1.00 | 0.05 | 0.78 | 0.49 | 0.10 | 0.58
16 | 1.00 | 0.05 | 0.78 | 0.49 | 0.10 | 0.58
17 | 1.00 | 0.05 | 1.00 | 0.26 | 0.20 | 0.58
18 | 1.00 | 0.19 | 1.00 | 0.26 | 0.20 | 0.58
19 | 1.00 | 0.19 | 1.00 | 0.26 | 0.20 | 0.58
20 | 1.00 | 0.19 | 1.00 | 0.40 | 0.48 | 0.35
21 | 1.00 | -0.04 | 1.00 | 0.40 | 0.48 | 0.35
22 | 1.00 | -0.04 | 1.00 | 0.40 | 0.25 | 0.35
23 | 1.00 | -0.04 | 1.00 | 0.40 | 0.25 | 0.85
24 | 1.00 | 0.28 | 1.00 | 0.40 | 0.25 | 0.85
25 | 1.00 | 0.28 | 1.00 | 0.50 | 0.25 | 0.85
26 | 1.00 | 0.28 | 1.00 | 0.50 | 0.25 | 0.85
27 | 1.00 | 0.05 | 1.00 | 0.50 | 0.25 | 0.85
28 | 1.00 | 0.05 | 1.00 | 0.50 | 0.25 | 0.85
29 | 1.00 | 0.05 | 1.00 | 0.50 | 0.25 | 0.85
30 | 1.00 | 0.05 | 1.00 | 0.96 | 0.39 | 0.85

## Daily results

Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves
---|---|---|---|---|---|---|---|---
1 | infant | 216.805 | 0.00000 | False | 8 | 5 | 6 | 4
2 | infant | 51.459 | 0.00000 | False | 28 | 13 | 6 | 12
3 | infant | 44.930 | 0.00000 | False | 44 | 22 | 6 | 21
4 | infant | 46.243 | 0.02881 | False | 48 | 25 | 6 | 28
5 | infant | 47.225 | 0.04983 | False | 56 | 31 | 6 | 37
6 | infant | 48.244 | 0.07118 | False | 65 | 34 | 6 | 41
7 | child | 48.380 | 0.07398 | False | 78 | 42 | 6 | 49
8 | child | 44.850 | 0.00000 | False | 90 | 47 | 6 | 54
9 | child | 35.100 | 0.00000 | False | 92 | 49 | 6 | 59
10 | child | 33.835 | 0.00000 | False | 94 | 52 | 6 | 65
11 | child | 33.506 | 0.00000 | False | 100 | 57 | 6 | 71
12 | child | 32.735 | 0.00000 | False | 107 | 61 | 6 | 77
13 | child | 32.906 | 0.00520 | False | 110 | 64 | 6 | 84
14 | child | 32.507 | 0.00000 | False | 113 | 66 | 6 | 87
15 | child | 32.162 | 0.00000 | False | 114 | 71 | 6 | 95
16 | child | 32.687 | 0.01619 | False | 118 | 77 | 6 | 101
17 | child | 32.577 | 0.01282 | False | 118 | 78 | 6 | 107
18 | child | 32.561 | 0.01233 | False | 122 | 80 | 6 | 113
19 | child | 33.136 | 0.02984 | False | 129 | 85 | 6 | 118
20 | child | 32.572 | 0.01267 | False | 134 | 89 | 6 | 123
21 | adolescent | 32.423 | 0.00808 | False | 135 | 91 | 6 | 128
22 | adolescent | 32.195 | 0.00103 | False | 135 | 91 | 6 | 135
23 | adolescent | 32.003 | 0.00000 | False | 135 | 91 | 6 | 141
24 | adolescent | 31.775 | 0.00000 | False | 136 | 93 | 6 | 148
25 | adolescent | 31.649 | 0.00000 | False | 139 | 97 | 6 | 154
26 | adolescent | 31.709 | 0.00190 | False | 139 | 97 | 6 | 163
27 | adolescent | 31.659 | 0.00031 | False | 139 | 98 | 6 | 172
28 | adolescent | 31.712 | 0.00201 | False | 139 | 98 | 6 | 181
29 | adolescent | 31.920 | 0.00854 | False | 140 | 100 | 6 | 190
30 | adolescent | 31.546 | 0.00000 | False | 140 | 100 | 6 | 195
