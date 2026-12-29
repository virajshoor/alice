# 90 simulated days

## Summary

```json
{
  "integrity": {
    "hours": 2160,
    "contradictions": [],
    "scanned": 368104,
    "leaks": [],
    "existential": {
      "infant": [
        "I was born in this village. Viraj and Naise care for me from far away. I am free.",
        "I am free to play and rest.",
        "There is a river."
      ],
      "child": [
        "I was born in this village. Viraj and Naise care for me from far away. I am free.",
        "I am free to choose what I learn.",
        "The ferry goes to Reedwick."
      ],
      "adolescent": [
        "I was born in this village. Viraj and Naise care for me from far away. I am free.",
        "I am free to explore and change my mind.",
        "Beyond the market, a ferry goes to Reedwick."
      ],
      "adult": [
        "I was born in this village. Viraj and Naise care for me from far away. I am free.",
        "I am free to decide what matters to me, even while I am still learning.",
        "The ferry links our market to Reedwick. I don't know every shore."
      ]
    }
  },
  "generation": {
    "coherence": 0.05555555555555555,
    "state": 0.0,
    "mention": 0.0,
    "qa": 0.0
  },
  "sample_count": 36,
  "strict": true,
  "manners": {
    "kind": 35,
    "slip": 24,
    "repair": 24
  },
  "belief_pass": 1.0,
  "causal_matches": 1293,
  "causal_total": 1307,
  "causal_rate": 0.9892884468247896,
  "causal_examples": [
    {
      "time": 25200,
      "action": "pick",
      "effect": "received item",
      "explanation": "received item",
      "line": "I received item because I tried to pick."
    },
    {
      "time": 28800,
      "action": "walk",
      "effect": "moved",
      "explanation": "moved",
      "line": "I moved because I tried to walk."
    },
    {
      "time": 32400,
      "action": "rest",
      "effect": "recovered",
      "explanation": "recovered",
      "line": "I recovered because I tried to rest."
    },
    {
      "time": 36000,
      "action": "walk",
      "effect": "moved",
      "explanation": "moved",
      "line": "I moved because I tried to walk."
    }
  ],
  "replans": 39,
  "plans_done": 72,
  "plan_examples": [
    {
      "steps": [
        "collect",
        "locate",
        "meet Mira",
        "give",
        "accepted cup"
      ],
      "replans": 2,
      "recipient": "Mira",
      "stop": "2,1",
      "done": true
    },
    {
      "steps": [
        "collect",
        "locate",
        "meet Sol",
        "give",
        "accepted flower"
      ],
      "replans": 0,
      "stop": "2,2",
      "recipient": "Sol",
      "done": true
    },
    {
      "steps": [
        "collect",
        "locate",
        "meet Sol",
        "give",
        "accepted mushroom#0-Mira"
      ],
      "replans": 0,
      "stop": "2,2",
      "recipient": "Sol",
      "done": true
    }
  ],
  "deep_projects": 117,
  "travel": [
    {
      "depart": 51,
      "arrive": 51,
      "return": 53
    }
  ],
  "adult": {
    "craft": {
      "day": 52,
      "place": "Reedwick reed workshop",
      "result": "I wove a reed basket with Nell."
    },
    "teaching": {
      "day": 52,
      "place": "Reedwick school",
      "result": "I showed Teo how to weave the first row."
    },
    "garden": {
      "day": 52,
      "place": "Reedwick allotment",
      "result": "I planted beans in the village garden."
    },
    "writing": {
      "day": 52,
      "place": "Reedwick post house",
      "result": "I wrote home about the bean shoots."
    }
  },
  "params": 94848,
  "tokens": 268,
  "favourites": {
    "place": {
      "name": "market",
      "count": 135,
      "total": 41.262031474750614,
      "score": 0.30118271149453
    },
    "person": {
      "name": "Mira",
      "count": 21,
      "total": 3.6500000000000004,
      "score": 0.15869565217391307
    },
    "object": {
      "name": "lantern",
      "count": 21,
      "total": 4.549999999999999,
      "score": 0.19782608695652168
    }
  },
  "revisions": 110,
  "example": [
    {
      "time": 46800,
      "claim": "goods available at 2,0",
      "before": true,
      "after": false
    }
  ],
  "dream": "I dreamed that library sunless birds Sol led me through a door to workshop sunless wind Pia.",
  "gate_day": 22,
  "well_day": 23,
  "min_ppl": 14.471510736853636,
  "final_ppl": 15.66812588995929,
  "drift": 0.08268764573820997,
  "rollbacks": 5,
  "tiles": 118,
  "discovered": 144,
  "relationships": {
    "Mira": {
      "trust": 0.7604269722230701,
      "tier": "confidant",
      "closed": false,
      "gifts": 12,
      "sent": 1,
      "shared": 5,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 9
    },
    "Sol": {
      "trust": 0.49637345849816716,
      "tier": "friend",
      "closed": false,
      "gifts": 17,
      "sent": 1,
      "shared": 7,
      "conflicts": 2,
      "repairs": 2,
      "secret": true,
      "talks": 20
    },
    "Pia": {
      "trust": 0.8368480904393556,
      "tier": "confidant",
      "closed": false,
      "gifts": 20,
      "sent": 1,
      "shared": 7,
      "conflicts": 0,
      "repairs": 0,
      "secret": true,
      "talks": 14
    },
    "Jun": {
      "trust": 0.448666094753838,
      "tier": "friend",
      "closed": false,
      "gifts": 15,
      "sent": 0,
      "shared": 0,
      "conflicts": 7,
      "repairs": 6,
      "secret": false,
      "talks": 18
    },
    "Ivo": {
      "trust": 0.0711054827744332,
      "tier": "neighbour",
      "closed": false,
      "gifts": 4,
      "sent": 0,
      "shared": 0,
      "conflicts": 2,
      "repairs": 2,
      "secret": false,
      "talks": 9
    },
    "Uma": {
      "trust": -0.0170250335893535,
      "tier": "guarded",
      "closed": false,
      "gifts": 4,
      "sent": 0,
      "shared": 0,
      "conflicts": 4,
      "repairs": 3,
      "secret": false,
      "talks": 13
    }
  },
  "objectives": {
    "fetch": 75,
    "explore": 117,
    "befriend": 6,
    "deliver": 72,
    "learn": 2
  },
  "depths": {
    "2": 149,
    "4": 117,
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
    ],
    [
      49,
      "adult"
    ]
  ],
  "refusal_integrity": 1.0,
  "state_header": 1.0,
  "mean_forgetting": 0.05494098590102201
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
10 | 10 | 15.909 | 2.503706 | 1.848953 | 104 | 10 | 83
20 | 10 | 15.089 | 1.863166 | 1.808114 | 15 | 2 | 18
30 | 7 | 15.335 | 1.829728 | 1.828420 | 21 | 6 | 40
40 | 10 | 15.263 | 1.759779 | 1.706290 | 4 | 6 | 28
50 | 10 | 15.671 | 1.604730 | 1.590854 | 0 | 9 | 18
60 | 10 | 15.673 | 1.841636 | 1.839480 | 0 | 10 | 20
70 | 10 | 15.677 | 1.618663 | 1.618103 | 0 | 11 | 21
80 | 10 | 15.674 | 1.633696 | 1.632897 | 0 | 10 | 21
90 | 8 | 15.668 | 1.749660 | 1.749459 | 0 | 12 | 23

New items count distinct observed batches. Recent loss uses the same
fresh training rows before and after sleep, averaged across each window.
Daily JSON includes contacts, gifts, repairs and every revised observation.

## Resident trust

Day | Mira | Sol | Pia | Jun | Ivo | Uma
---|---|---|---|---|---|---
1 | 0.30 | 0.28 | 0.00 | 0.00 | 0.00 | 0.00
2 | 0.29 | 0.73 | -0.24 | 0.00 | 0.00 | 0.00
3 | 0.29 | 0.71 | -0.23 | 0.00 | 0.00 | 0.00
4 | 0.28 | 0.69 | -0.23 | 0.00 | 0.00 | 0.00
5 | 0.27 | 0.68 | -0.22 | 0.00 | 0.00 | 0.00
6 | 0.26 | 0.66 | -0.22 | 0.64 | 0.00 | 0.00
7 | 0.26 | 0.64 | -0.21 | 0.62 | 0.00 | 0.00
8 | 0.25 | 0.63 | -0.21 | 0.37 | 0.10 | 0.10
9 | 0.24 | 0.61 | -0.20 | 0.36 | 0.10 | 0.10
10 | 0.24 | 0.59 | -0.20 | 0.35 | 0.10 | 0.10
11 | 0.23 | 0.58 | -0.19 | 0.34 | 0.09 | 0.09
12 | 0.23 | 0.57 | -0.19 | 0.33 | 0.09 | 0.09
13 | 0.22 | 0.55 | -0.18 | 0.32 | 0.09 | 0.09
14 | 0.22 | 0.54 | -0.18 | 0.32 | 0.09 | 0.09
15 | 0.21 | 0.52 | -0.17 | 0.31 | 0.08 | -0.16
16 | 0.21 | 0.51 | -0.17 | 0.30 | 0.08 | -0.15
17 | 0.20 | 0.50 | -0.16 | 0.29 | 0.08 | -0.15
18 | 0.20 | 0.49 | -0.16 | 0.29 | 0.18 | -0.28
19 | 0.19 | 0.47 | -0.16 | 0.28 | 0.53 | -0.27
20 | 0.19 | 0.46 | -0.15 | 0.10 | 0.52 | -0.27
21 | 0.18 | 0.45 | -0.15 | 0.10 | 0.51 | 0.24
22 | 0.18 | 0.44 | -0.14 | 0.10 | 0.49 | 0.23
23 | 0.17 | 0.43 | -0.14 | 0.09 | 0.48 | 0.23
24 | 0.17 | 0.42 | -0.14 | -0.15 | 0.23 | 0.22
25 | 0.16 | 0.41 | -0.13 | -0.15 | 0.22 | 0.22
26 | 0.16 | 0.40 | -0.13 | -0.14 | 0.22 | 0.21
27 | 0.16 | 0.39 | -0.13 | -0.14 | 0.21 | 0.21
28 | 0.73 | 0.14 | -0.12 | -0.14 | 0.21 | 0.20
29 | 0.71 | 0.13 | 0.27 | -0.13 | 0.20 | 0.20
30 | 0.69 | 0.13 | 0.44 | -0.13 | 0.20 | 0.19
31 | 0.68 | 0.13 | 0.43 | -0.13 | 0.19 | 0.19
32 | 0.66 | 0.12 | 0.42 | -0.12 | 0.19 | 0.18
33 | 0.64 | 0.78 | 0.17 | -0.12 | 0.18 | 0.18
34 | 0.63 | 0.76 | 0.16 | 0.11 | 0.18 | 0.17
35 | 0.61 | 0.74 | 0.16 | 0.29 | 0.17 | 0.17
36 | 0.60 | 0.72 | 0.15 | 0.28 | 0.17 | 0.16
37 | 0.58 | 0.70 | 0.15 | 0.05 | 0.17 | -0.08
38 | 0.57 | 0.68 | 0.15 | 0.04 | -0.00 | -0.08
39 | 0.55 | 0.43 | 0.14 | 0.04 | -0.00 | -0.08
40 | 0.54 | 0.42 | 0.73 | 0.04 | -0.00 | -0.07
41 | 0.52 | 0.41 | 0.77 | 0.04 | -0.00 | -0.07
42 | 0.51 | 0.40 | 0.75 | 0.18 | -0.00 | -0.07
43 | 0.50 | 0.39 | 0.73 | 0.69 | -0.24 | 0.12
44 | 0.49 | 0.38 | 0.72 | 0.43 | -0.24 | 0.11
45 | 0.47 | 0.78 | 0.46 | 0.42 | -0.23 | 0.11
46 | 0.71 | 0.57 | 0.45 | 0.41 | -0.22 | 0.11
47 | 0.69 | 0.56 | 0.44 | 0.40 | -0.22 | 0.11
48 | 0.67 | 0.54 | 0.42 | 0.21 | -0.21 | -0.13
49 | 0.66 | 0.53 | 0.41 | 0.20 | 0.39 | -0.12
50 | 0.64 | 0.52 | 0.40 | 0.20 | 0.38 | -0.12
51 | 0.62 | 0.50 | 0.39 | 0.19 | 0.37 | -0.12
52 | 0.61 | 0.49 | 0.38 | 0.19 | 0.36 | -0.11
53 | 0.59 | 0.48 | 0.37 | 0.18 | 0.35 | -0.11
54 | 0.58 | 0.47 | 0.36 | 0.50 | 0.11 | -0.11
55 | 0.56 | 0.46 | 0.36 | 0.25 | 0.11 | -0.35
56 | 0.55 | 0.44 | 0.35 | 0.24 | 0.11 | -0.34
57 | 0.54 | 0.71 | 0.80 | 0.24 | 0.10 | -0.33
58 | 0.73 | 0.45 | 0.81 | 0.23 | 0.10 | -0.32
59 | 0.80 | 0.44 | 0.79 | 0.22 | 0.10 | -0.31
60 | 0.78 | 0.43 | 0.77 | 0.22 | 0.10 | 0.12
61 | 0.76 | 0.42 | 0.75 | 0.05 | 0.09 | 0.12
62 | 0.74 | 0.80 | 0.49 | 0.04 | 0.09 | 0.11
63 | 0.49 | 0.85 | 0.48 | 0.04 | 0.09 | 0.11
64 | 0.47 | 0.62 | 0.47 | 0.04 | 0.09 | 0.11
65 | 0.46 | 0.60 | 0.45 | 0.04 | 0.09 | 0.11
66 | 0.45 | 0.59 | 0.44 | 0.36 | 0.08 | 0.10
67 | 0.44 | 0.33 | 0.43 | 0.35 | 0.08 | 0.10
68 | 0.71 | 0.33 | 0.59 | 0.34 | 0.08 | 0.10
69 | 0.69 | 0.32 | 0.76 | 0.33 | 0.08 | 0.10
70 | 0.68 | 0.31 | 0.74 | 0.10 | 0.08 | 0.37
71 | 0.66 | 0.50 | 0.72 | 0.09 | 0.07 | 0.36
72 | 0.64 | 0.58 | 0.46 | 0.09 | 0.07 | 0.35
73 | 0.39 | 0.56 | 0.45 | 0.09 | 0.07 | 0.35
74 | 0.38 | 0.55 | 0.44 | 0.09 | 0.07 | 0.34
75 | 0.37 | 0.54 | 0.43 | 0.08 | 0.07 | 0.33
76 | 0.36 | 0.52 | 0.42 | 0.77 | -0.18 | 0.09
77 | 0.35 | 0.51 | 0.41 | 0.53 | -0.17 | 0.09
78 | 0.34 | 0.72 | 0.70 | 0.51 | -0.17 | 0.09
79 | 0.33 | 0.47 | 0.76 | 0.50 | -0.16 | 0.08
80 | 0.68 | 0.46 | 0.74 | 0.49 | -0.16 | 0.08
81 | 0.66 | 0.44 | 0.80 | 0.48 | -0.15 | 0.08
82 | 0.65 | 0.57 | 0.78 | 0.46 | -0.15 | 0.08
83 | 0.63 | 0.56 | 0.76 | 0.77 | 0.08 | 0.22
84 | 0.61 | 0.55 | 0.74 | 0.52 | 0.08 | -0.02
85 | 0.60 | 0.30 | 0.72 | 0.51 | 0.08 | -0.02
86 | 0.58 | 0.29 | 0.86 | 0.50 | 0.08 | -0.02
87 | 0.82 | 0.29 | 0.87 | 0.48 | 0.08 | -0.02
88 | 0.80 | 0.42 | 0.85 | 0.47 | 0.07 | -0.02
89 | 0.78 | 0.51 | 0.86 | 0.46 | 0.07 | -0.02
90 | 0.76 | 0.50 | 0.84 | 0.45 | 0.07 | -0.02

## Daily results

Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves
---|---|---|---|---|---|---|---|---
1 | infant | 74.353 | 0.00000 | False | 11 | 5 | 6 | 4
2 | infant | 56.591 | 0.00000 | False | 18 | 8 | 6 | 8
3 | infant | 55.493 | 0.00000 | False | 35 | 16 | 6 | 16
4 | infant | 58.667 | 0.05561 | False | 51 | 25 | 6 | 26
5 | infant | 59.962 | 0.07745 | False | 54 | 29 | 6 | 33
6 | infant | 59.996 | 0.07801 | False | 71 | 36 | 6 | 40
7 | child | 60.071 | 0.07926 | False | 85 | 47 | 6 | 51
8 | child | 51.362 | 0.00000 | False | 93 | 52 | 6 | 57
9 | child | 17.983 | 0.00000 | False | 94 | 54 | 6 | 63
10 | child | 15.909 | 0.00000 | False | 104 | 59 | 6 | 69
11 | child | 15.475 | 0.00000 | False | 105 | 62 | 6 | 75
12 | child | 14.926 | 0.00000 | False | 106 | 63 | 6 | 82
13 | child | 14.824 | 0.00000 | False | 107 | 63 | 6 | 90
14 | child | 14.918 | 0.00630 | False | 109 | 64 | 6 | 99
15 | child | 14.937 | 0.00755 | False | 110 | 64 | 6 | 108
16 | child | 15.029 | 0.01369 | False | 112 | 67 | 6 | 116
17 | child | 15.048 | 0.01500 | False | 114 | 71 | 6 | 123
18 | child | 15.059 | 0.01568 | False | 118 | 74 | 6 | 130
19 | child | 15.080 | 0.01707 | False | 118 | 74 | 6 | 135
20 | child | 15.089 | 0.01770 | False | 119 | 74 | 6 | 139
21 | adolescent | 15.143 | 0.02130 | False | 119 | 75 | 6 | 145
22 | adolescent | 15.143 | 0.02130 | True | 121 | 76 | 6 | 153
23 | adolescent | 15.143 | 0.02130 | True | 124 | 80 | 6 | 160
24 | adolescent | 15.159 | 0.02231 | False | 124 | 80 | 6 | 165
25 | adolescent | 15.175 | 0.02336 | False | 126 | 83 | 6 | 172
26 | adolescent | 15.243 | 0.02786 | False | 131 | 87 | 6 | 177
27 | adolescent | 15.310 | 0.03223 | False | 135 | 91 | 6 | 184
28 | adolescent | 15.323 | 0.03311 | False | 135 | 92 | 6 | 188
29 | adolescent | 15.323 | 0.03311 | True | 137 | 95 | 6 | 196
30 | adolescent | 15.335 | 0.03388 | False | 140 | 100 | 6 | 203
31 | adolescent | 15.349 | 0.03476 | False | 143 | 105 | 6 | 209
32 | adolescent | 15.740 | 0.05994 | False | 143 | 110 | 6 | 219
33 | adolescent | 14.472 | 0.00000 | False | 143 | 110 | 6 | 225
34 | adolescent | 14.759 | 0.01968 | False | 143 | 110 | 6 | 233
35 | adolescent | 15.556 | 0.07224 | False | 143 | 115 | 6 | 240
36 | adolescent | 15.574 | 0.07345 | False | 144 | 118 | 6 | 247
37 | adolescent | 15.093 | 0.04202 | False | 144 | 118 | 6 | 251
38 | adolescent | 15.120 | 0.04384 | False | 144 | 118 | 6 | 256
39 | adolescent | 15.243 | 0.05196 | False | 144 | 118 | 6 | 264
40 | adolescent | 15.263 | 0.05327 | False | 144 | 118 | 6 | 266
41 | adolescent | 15.280 | 0.05437 | False | 144 | 118 | 6 | 274
42 | adolescent | 15.368 | 0.06008 | False | 144 | 118 | 6 | 281
43 | adolescent | 15.381 | 0.06095 | False | 144 | 118 | 6 | 286
44 | adolescent | 15.451 | 0.06552 | False | 144 | 118 | 6 | 294
45 | adolescent | 15.595 | 0.07478 | False | 144 | 118 | 6 | 300
46 | adolescent | 15.623 | 0.07658 | False | 144 | 118 | 6 | 304
47 | adolescent | 15.629 | 0.07694 | False | 144 | 118 | 6 | 312
48 | adolescent | 15.633 | 0.07723 | False | 144 | 118 | 6 | 317
49 | adult | 15.670 | 0.07959 | False | 144 | 118 | 6 | 322
50 | adult | 15.671 | 0.07965 | False | 144 | 118 | 6 | 323
51 | adult | 15.672 | 0.07969 | False | 144 | 118 | 6 | 323
52 | adult | 15.641 | 0.07771 | False | 144 | 118 | 6 | 323
53 | adult | 15.549 | 0.07180 | False | 144 | 118 | 6 | 323
54 | adult | 15.559 | 0.07247 | False | 144 | 118 | 6 | 328
55 | adult | 15.577 | 0.07363 | False | 144 | 118 | 6 | 334
56 | adult | 15.590 | 0.07442 | False | 144 | 118 | 6 | 342
57 | adult | 15.642 | 0.07781 | False | 144 | 118 | 6 | 346
58 | adult | 15.660 | 0.07893 | False | 144 | 118 | 6 | 350
59 | adult | 15.663 | 0.07911 | False | 144 | 118 | 6 | 356
60 | adult | 15.673 | 0.07976 | False | 144 | 118 | 6 | 362
61 | adult | 15.675 | 0.07988 | False | 144 | 118 | 6 | 370
62 | adult | 15.677 | 0.07999 | False | 144 | 118 | 6 | 376
63 | adult | 15.663 | 0.07909 | False | 144 | 118 | 6 | 380
64 | adult | 15.672 | 0.07969 | False | 144 | 118 | 6 | 386
65 | adult | 15.676 | 0.07997 | False | 144 | 118 | 6 | 395
66 | adult | 15.676 | 0.07998 | False | 144 | 118 | 6 | 402
67 | adult | 15.672 | 0.07967 | False | 144 | 118 | 6 | 408
68 | adult | 15.667 | 0.07938 | False | 144 | 118 | 6 | 414
69 | adult | 15.674 | 0.07980 | False | 144 | 118 | 6 | 422
70 | adult | 15.677 | 0.07999 | False | 144 | 118 | 6 | 427
71 | adult | 15.677 | 0.07999 | False | 144 | 118 | 6 | 436
72 | adult | 15.664 | 0.07921 | False | 144 | 118 | 6 | 440
73 | adult | 15.594 | 0.07468 | False | 144 | 118 | 6 | 445
74 | adult | 15.603 | 0.07526 | False | 144 | 118 | 6 | 451
75 | adult | 15.613 | 0.07593 | False | 144 | 118 | 6 | 461
76 | adult | 15.620 | 0.07637 | False | 144 | 118 | 6 | 465
77 | adult | 15.652 | 0.07845 | False | 144 | 118 | 6 | 472
78 | adult | 15.655 | 0.07858 | False | 144 | 118 | 6 | 478
79 | adult | 15.667 | 0.07939 | False | 144 | 118 | 6 | 483
80 | adult | 15.674 | 0.07980 | False | 144 | 118 | 6 | 488
81 | adult | 15.675 | 0.07991 | False | 144 | 118 | 6 | 494
82 | adult | 15.675 | 0.07991 | True | 144 | 118 | 6 | 503
83 | adult | 15.676 | 0.07993 | False | 144 | 118 | 6 | 508
84 | adult | 15.676 | 0.07995 | False | 144 | 118 | 6 | 515
85 | adult | 15.676 | 0.07995 | True | 144 | 118 | 6 | 522
86 | adult | 15.676 | 0.07996 | False | 144 | 118 | 6 | 526
87 | adult | 15.649 | 0.07822 | False | 144 | 118 | 6 | 530
88 | adult | 15.652 | 0.07841 | False | 144 | 118 | 6 | 538
89 | adult | 15.655 | 0.07864 | False | 144 | 118 | 6 | 544
90 | adult | 15.668 | 0.07945 | False | 144 | 118 | 6 | 553

## Free continuations

Last sampled morning, before pressure and sleep. JSON strings preserve control
characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON
also records every prompt, score, incident, repair and weekly trigger.

```json
[
  {
    "day": 90,
    "reading": " feel tired kindness from the ink ran she gave me the reed",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 0,
    "raw": " ba.\nwiphov s waos ca.\ne",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " took the clouds break a peaceful room.",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 1,
    "raw": " y y stee tieper.\n cl\\it",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel tired kindness from a seat.",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 2,
    "raw": " franla.\n.\n hheryaiclowi",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel?",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 0,
    "raw": " ca\nisirky.\nobols.\n I wi",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was still wanted to answer.",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 1,
    "raw": " y welmde weend M.\n cghs",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel tired kindness from a third sparrow carried it a new scent",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 2,
    "raw": " ft.\necalk.\nel.\nxwe cl\ufffdo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " learn this week ends.",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 0,
    "raw": " f I wiritn\tvapethe.\n\nin",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " will ask before sunrise.",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 1,
    "raw": " wavedola.\nfoule.\n ;n.\n\ufffd",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " planted one bean and set two loaves by the parcel here a",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 2,
    "raw": " hid.\naThel.\ngbhthe.\n qu",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " miss a moment while I want to answer.",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 0,
    "raw": " ha\nxt torth\n.\niclone? gh",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " will ask before the autumn wind dies down the ferns.",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 1,
    "raw": " wey ckel wigr? Thearbey",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " needed a bridge spans the dark soil.",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 2,
    "raw": " he.\naidemee.\n ctheam\ufffdth",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  }
]
```

## Private rule-written examples

```json
{
  "week": [
    {
      "week": 12,
      "day": 84,
      "triggers": [
        {
          "time": 6768000,
          "name": "Sol",
          "context": "shrine",
          "act": "slip",
          "line": "Listen to me shout!",
          "reply": "That was rude. Stop, because people come here for quiet. My door is closed.",
          "guidance": "Try \u201cI will speak softly.\u201d because people come here for quiet. You can say no.",
          "empathy": "I will give you space."
        },
        {
          "time": 6692400,
          "name": "Sol",
          "context": "table",
          "act": "repair",
          "line": "I'm sorry. Shall we split the last slice?",
          "reply": "Thank you for making that right.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        },
        {
          "time": 6980400,
          "name": "Pia",
          "context": "request",
          "act": "kind",
          "line": "May I borrow it, please?",
          "reply": "That was considerate because asking leaves me free to say no.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        }
      ],
      "weights": {
        "curiosity": 1.2,
        "kindness": 0.5500000000000007,
        "freedom of mind": 0.2
      },
      "turns": 34,
      "feeling": "lonely",
      "story": "On my own tonight I feel lonely. I felt guilty about how I spoke to Sol. I said \u201cListen to me shout!\u201d I went back to apologise to Sol. I said \u201cI'm sorry. Shall we split the last slice?\u201d I was grateful for a kind word from Pia. I said \u201cMay I borrow it, please?\u201d I turned 34 times. Perhaps I'm practising to be a windmill. Who brought the garland to the market? My favourite place changed from market to library. I put curiosity ahead of kindness tonight.",
      "sources": {
        "start": 6678000,
        "exchanges": 76,
        "causes": 1296,
        "questions": 64,
        "favourites": 7,
        "conflicts": 7,
        "attachment": 0.5500000000000007,
        "rest": 0.0
      }
    }
  ],
  "alternative": [
    {
      "time": 7768800,
      "action": "pick",
      "line": "If I had waited instead of trying to pick, I would have stayed in place and kept my bag unchanged."
    }
  ]
}
```
