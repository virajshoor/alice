# 90 simulated days

## Summary

```json
{
  "integrity": {
    "hours": 2160,
    "contradictions": [],
    "scanned": 354797,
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
    "coherence": 0.0,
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
  "params": 41472,
  "tokens": 312,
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
  "min_ppl": 18.01178663392786,
  "final_ppl": 19.217725845665214,
  "drift": 0.06695278132296933,
  "rollbacks": 0,
  "tiles": 118,
  "discovered": 144,
  "relationships": {
    "Mira": {
      "trust": 0.85196195895999,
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
      "trust": 0.2209596131846973,
      "tier": "neighbour",
      "closed": false,
      "gifts": 17,
      "sent": 1,
      "shared": 6,
      "conflicts": 3,
      "repairs": 2,
      "secret": true,
      "talks": 20
    },
    "Pia": {
      "trust": 0.9402311481273081,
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
      "trust": 0.5172083399901078,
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
  "mean_forgetting": 0.03124017074419681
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
10 | 10 | 21.338 | 2.582674 | 1.881512 | 104 | 10 | 83
20 | 10 | 20.137 | 1.864322 | 1.713799 | 15 | 2 | 18
30 | 10 | 18.024 | 2.426378 | 2.333969 | 21 | 6 | 40
40 | 10 | 18.371 | 2.206834 | 2.161536 | 4 | 6 | 28
50 | 10 | 18.841 | 2.146696 | 2.116945 | 0 | 9 | 18
60 | 10 | 18.827 | 3.381414 | 3.340386 | 0 | 10 | 20
70 | 10 | 19.069 | 2.722321 | 2.711233 | 0 | 11 | 21
80 | 10 | 19.136 | 2.592908 | 2.587344 | 0 | 10 | 21
90 | 10 | 19.218 | 2.642391 | 2.639197 | 0 | 12 | 23

New items count distinct observed batches. Recent loss uses the same
fresh training rows before and after sleep, averaged across each window.
Daily JSON includes contacts, gifts, repairs and every revised observation.

## Resident trust

Day | Mira | Sol | Pia | Jun | Ivo | Uma
---|---|---|---|---|---|---
1 | 0.30 | 0.28 | 0.00 | 0.00 | 0.00 | 0.00
2 | 0.29 | 0.75 | -0.24 | 0.00 | 0.00 | 0.00
3 | 0.29 | 0.73 | -0.23 | 0.00 | 0.00 | 0.00
4 | 0.28 | 0.71 | -0.23 | 0.00 | 0.00 | 0.00
5 | 0.27 | 0.69 | -0.22 | 0.00 | 0.00 | 0.00
6 | 0.26 | 0.68 | -0.22 | 0.64 | 0.00 | 0.00
7 | 0.26 | 0.66 | -0.21 | 0.62 | 0.00 | 0.00
8 | 0.25 | 0.64 | -0.21 | 0.37 | 0.10 | 0.10
9 | 0.24 | 0.63 | -0.20 | 0.36 | 0.10 | 0.10
10 | 0.24 | 0.61 | -0.20 | 0.35 | 0.10 | 0.10
11 | 0.23 | 0.60 | -0.19 | 0.34 | 0.09 | 0.09
12 | 0.23 | 0.58 | -0.19 | 0.33 | 0.09 | 0.09
13 | 0.22 | 0.57 | -0.18 | 0.32 | 0.09 | 0.09
14 | 0.22 | 0.55 | -0.18 | 0.32 | 0.09 | 0.09
15 | 0.21 | 0.54 | -0.17 | 0.31 | 0.08 | -0.16
16 | 0.21 | 0.53 | -0.17 | 0.30 | 0.08 | -0.15
17 | 0.20 | 0.51 | -0.16 | 0.29 | 0.08 | -0.15
18 | 0.20 | 0.50 | -0.16 | 0.29 | 0.18 | -0.28
19 | 0.19 | 0.49 | -0.16 | 0.28 | 0.53 | -0.27
20 | 0.19 | 0.47 | -0.15 | 0.10 | 0.52 | -0.27
21 | 0.18 | 0.46 | -0.15 | 0.10 | 0.51 | 0.24
22 | 0.18 | 0.45 | -0.14 | 0.10 | 0.49 | 0.23
23 | 0.17 | 0.44 | -0.14 | 0.09 | 0.48 | 0.23
24 | 0.17 | 0.43 | -0.14 | -0.15 | 0.23 | 0.22
25 | 0.16 | 0.42 | -0.13 | -0.15 | 0.22 | 0.22
26 | 0.16 | 0.41 | -0.13 | -0.14 | 0.22 | 0.21
27 | 0.16 | 0.40 | -0.13 | -0.14 | 0.21 | 0.21
28 | 0.76 | 0.15 | -0.12 | -0.14 | 0.21 | 0.20
29 | 0.75 | 0.14 | 0.27 | -0.13 | 0.20 | 0.20
30 | 0.73 | 0.14 | 0.44 | -0.13 | 0.20 | 0.19
31 | 0.71 | 0.14 | 0.43 | -0.13 | 0.19 | 0.19
32 | 0.69 | 0.13 | 0.42 | -0.12 | 0.19 | 0.18
33 | 0.67 | 0.84 | 0.17 | -0.12 | 0.18 | 0.18
34 | 0.66 | 0.82 | 0.16 | 0.11 | 0.18 | 0.17
35 | 0.64 | 0.80 | 0.16 | 0.29 | 0.17 | 0.17
36 | 0.62 | 0.78 | 0.15 | 0.28 | 0.17 | 0.16
37 | 0.61 | 0.76 | 0.15 | 0.05 | 0.17 | -0.08
38 | 0.59 | 0.74 | 0.15 | 0.04 | -0.00 | -0.08
39 | 0.58 | 0.48 | 0.14 | 0.04 | -0.00 | -0.08
40 | 0.56 | 0.47 | 0.76 | 0.04 | -0.00 | -0.07
41 | 0.55 | 0.46 | 0.84 | 0.04 | -0.00 | -0.07
42 | 0.54 | 0.45 | 0.81 | 0.18 | -0.00 | -0.07
43 | 0.52 | 0.44 | 0.79 | 0.70 | -0.24 | 0.12
44 | 0.51 | 0.42 | 0.77 | 0.44 | -0.24 | 0.11
45 | 0.50 | 0.82 | 0.51 | 0.43 | -0.23 | 0.11
46 | 0.75 | 0.67 | 0.50 | 0.42 | -0.22 | 0.11
47 | 0.73 | 0.65 | 0.49 | 0.41 | -0.22 | 0.11
48 | 0.71 | 0.63 | 0.48 | 0.22 | -0.21 | -0.13
49 | 0.69 | 0.62 | 0.47 | 0.21 | 0.39 | -0.12
50 | 0.67 | 0.60 | 0.45 | 0.21 | 0.38 | -0.12
51 | 0.66 | 0.59 | 0.44 | 0.20 | 0.37 | -0.12
52 | 0.64 | 0.57 | 0.43 | 0.20 | 0.36 | -0.11
53 | 0.63 | 0.56 | 0.42 | 0.19 | 0.35 | -0.11
54 | 0.61 | 0.54 | 0.41 | 0.51 | 0.11 | -0.11
55 | 0.59 | 0.53 | 0.40 | 0.25 | 0.11 | -0.35
56 | 0.58 | 0.52 | 0.39 | 0.25 | 0.11 | -0.34
57 | 0.57 | 0.77 | 0.88 | 0.24 | 0.10 | -0.33
58 | 0.78 | 0.51 | 0.90 | 0.24 | 0.10 | -0.32
59 | 0.90 | 0.49 | 0.88 | 0.23 | 0.10 | -0.31
60 | 0.87 | 0.48 | 0.86 | 0.22 | 0.10 | 0.12
61 | 0.85 | 0.47 | 0.84 | 0.05 | 0.09 | 0.12
62 | 0.83 | 0.90 | 0.57 | 0.05 | 0.09 | 0.11
63 | 0.57 | 0.96 | 0.56 | 0.05 | 0.09 | 0.11
64 | 0.56 | 0.73 | 0.55 | 0.05 | 0.09 | 0.11
65 | 0.54 | 0.71 | 0.53 | 0.05 | 0.09 | 0.11
66 | 0.53 | 0.69 | 0.52 | 0.37 | 0.08 | 0.10
67 | 0.52 | 0.44 | 0.51 | 0.36 | 0.08 | 0.10
68 | 0.78 | 0.42 | 0.65 | 0.35 | 0.08 | 0.10
69 | 0.76 | 0.41 | 0.84 | 0.34 | 0.08 | 0.10
70 | 0.74 | 0.40 | 0.82 | 0.10 | 0.08 | 0.37
71 | 0.72 | 0.58 | 0.80 | 0.10 | 0.07 | 0.36
72 | 0.70 | 0.69 | 0.54 | 0.10 | 0.07 | 0.35
73 | 0.44 | 0.67 | 0.53 | 0.09 | 0.07 | 0.35
74 | 0.43 | 0.65 | 0.51 | 0.09 | 0.07 | 0.34
75 | 0.42 | 0.64 | 0.50 | 0.09 | 0.07 | 0.33
76 | 0.41 | 0.62 | 0.49 | 0.83 | -0.18 | 0.09
77 | 0.40 | 0.61 | 0.48 | 0.59 | -0.17 | 0.09
78 | 0.39 | 0.81 | 0.76 | 0.57 | -0.17 | 0.09
79 | 0.38 | 0.55 | 0.83 | 0.56 | -0.16 | 0.08
80 | 0.71 | 0.53 | 0.81 | 0.54 | -0.16 | 0.08
81 | 0.69 | 0.52 | 0.90 | 0.53 | -0.15 | 0.08
82 | 0.67 | 0.63 | 0.88 | 0.52 | -0.15 | 0.08
83 | 0.66 | 0.61 | 0.86 | 0.85 | 0.08 | 0.22
84 | 0.64 | 0.60 | 0.83 | 0.60 | 0.08 | -0.02
85 | 0.62 | 0.35 | 0.81 | 0.59 | 0.08 | -0.02
86 | 0.61 | 0.35 | 0.97 | 0.57 | 0.08 | -0.02
87 | 0.92 | 0.34 | 0.97 | 0.56 | 0.08 | -0.02
88 | 0.90 | 0.47 | 0.95 | 0.54 | 0.07 | -0.02
89 | 0.87 | 0.23 | 0.96 | 0.53 | 0.07 | -0.02
90 | 0.85 | 0.22 | 0.94 | 0.52 | 0.07 | -0.02

## Daily results

Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves
---|---|---|---|---|---|---|---|---
1 | infant | 116.158 | 0.00000 | False | 11 | 5 | 6 | 4
2 | infant | 78.872 | 0.00000 | False | 18 | 8 | 6 | 8
3 | infant | 81.115 | 0.02804 | False | 35 | 16 | 6 | 16
4 | infant | 82.034 | 0.03930 | False | 51 | 25 | 6 | 26
5 | infant | 82.867 | 0.04941 | False | 54 | 29 | 6 | 33
6 | infant | 82.618 | 0.04640 | False | 71 | 36 | 6 | 40
7 | child | 83.614 | 0.05838 | False | 85 | 47 | 6 | 51
8 | child | 35.680 | 0.00000 | False | 93 | 52 | 6 | 57
9 | child | 23.472 | 0.00000 | False | 94 | 54 | 6 | 63
10 | child | 21.338 | 0.00000 | False | 104 | 59 | 6 | 69
11 | child | 20.580 | 0.00000 | False | 105 | 62 | 6 | 75
12 | child | 20.242 | 0.00000 | False | 106 | 63 | 6 | 82
13 | child | 19.841 | 0.00000 | False | 107 | 63 | 6 | 90
14 | child | 19.897 | 0.00281 | False | 109 | 64 | 6 | 99
15 | child | 19.749 | 0.00000 | False | 110 | 64 | 6 | 108
16 | child | 19.658 | 0.00000 | False | 112 | 67 | 6 | 116
17 | child | 19.644 | 0.00000 | False | 114 | 71 | 6 | 123
18 | child | 19.860 | 0.01093 | False | 118 | 74 | 6 | 130
19 | child | 20.251 | 0.03042 | False | 118 | 74 | 6 | 135
20 | child | 20.137 | 0.02481 | False | 119 | 74 | 6 | 139
21 | adolescent | 19.959 | 0.01590 | False | 119 | 75 | 6 | 145
22 | adolescent | 19.165 | 0.00000 | False | 121 | 76 | 6 | 153
23 | adolescent | 18.425 | 0.00000 | False | 124 | 80 | 6 | 160
24 | adolescent | 18.565 | 0.00756 | False | 124 | 80 | 6 | 165
25 | adolescent | 18.250 | 0.00000 | False | 126 | 83 | 6 | 172
26 | adolescent | 18.187 | 0.00000 | False | 131 | 87 | 6 | 177
27 | adolescent | 18.046 | 0.00000 | False | 135 | 91 | 6 | 184
28 | adolescent | 18.044 | 0.00000 | False | 135 | 92 | 6 | 188
29 | adolescent | 18.016 | 0.00000 | False | 137 | 95 | 6 | 196
30 | adolescent | 18.024 | 0.00041 | False | 140 | 100 | 6 | 203
31 | adolescent | 18.012 | 0.00000 | False | 143 | 105 | 6 | 209
32 | adolescent | 18.034 | 0.00124 | False | 143 | 110 | 6 | 219
33 | adolescent | 18.070 | 0.00322 | False | 143 | 110 | 6 | 225
34 | adolescent | 18.055 | 0.00240 | False | 143 | 110 | 6 | 233
35 | adolescent | 18.195 | 0.01012 | False | 143 | 115 | 6 | 240
36 | adolescent | 18.187 | 0.00969 | False | 144 | 118 | 6 | 247
37 | adolescent | 18.247 | 0.01297 | False | 144 | 118 | 6 | 251
38 | adolescent | 18.361 | 0.01922 | False | 144 | 118 | 6 | 256
39 | adolescent | 18.317 | 0.01678 | False | 144 | 118 | 6 | 264
40 | adolescent | 18.371 | 0.01976 | False | 144 | 118 | 6 | 266
41 | adolescent | 18.424 | 0.02260 | False | 144 | 118 | 6 | 274
42 | adolescent | 18.487 | 0.02606 | False | 144 | 118 | 6 | 281
43 | adolescent | 18.595 | 0.03189 | False | 144 | 118 | 6 | 286
44 | adolescent | 18.603 | 0.03232 | False | 144 | 118 | 6 | 294
45 | adolescent | 18.639 | 0.03425 | False | 144 | 118 | 6 | 300
46 | adolescent | 18.679 | 0.03636 | False | 144 | 118 | 6 | 304
47 | adolescent | 18.706 | 0.03784 | False | 144 | 118 | 6 | 312
48 | adolescent | 18.807 | 0.04321 | False | 144 | 118 | 6 | 317
49 | adult | 18.942 | 0.05035 | False | 144 | 118 | 6 | 322
50 | adult | 18.841 | 0.04501 | False | 144 | 118 | 6 | 323
51 | adult | 18.596 | 0.03193 | False | 144 | 118 | 6 | 323
52 | adult | 18.316 | 0.01676 | False | 144 | 118 | 6 | 323
53 | adult | 18.177 | 0.00916 | False | 144 | 118 | 6 | 323
54 | adult | 18.328 | 0.01740 | False | 144 | 118 | 6 | 328
55 | adult | 18.490 | 0.02619 | False | 144 | 118 | 6 | 334
56 | adult | 18.636 | 0.03408 | False | 144 | 118 | 6 | 342
57 | adult | 18.697 | 0.03734 | False | 144 | 118 | 6 | 346
58 | adult | 18.722 | 0.03870 | False | 144 | 118 | 6 | 350
59 | adult | 18.794 | 0.04249 | False | 144 | 118 | 6 | 356
60 | adult | 18.827 | 0.04429 | False | 144 | 118 | 6 | 362
61 | adult | 18.851 | 0.04554 | False | 144 | 118 | 6 | 370
62 | adult | 18.919 | 0.04915 | False | 144 | 118 | 6 | 376
63 | adult | 18.926 | 0.04951 | False | 144 | 118 | 6 | 380
64 | adult | 18.954 | 0.05096 | False | 144 | 118 | 6 | 386
65 | adult | 18.994 | 0.05312 | False | 144 | 118 | 6 | 395
66 | adult | 18.997 | 0.05327 | False | 144 | 118 | 6 | 402
67 | adult | 18.993 | 0.05304 | False | 144 | 118 | 6 | 408
68 | adult | 19.035 | 0.05528 | False | 144 | 118 | 6 | 414
69 | adult | 19.066 | 0.05685 | False | 144 | 118 | 6 | 422
70 | adult | 19.069 | 0.05703 | False | 144 | 118 | 6 | 427
71 | adult | 19.089 | 0.05810 | False | 144 | 118 | 6 | 436
72 | adult | 19.070 | 0.05707 | False | 144 | 118 | 6 | 440
73 | adult | 19.083 | 0.05775 | False | 144 | 118 | 6 | 445
74 | adult | 19.120 | 0.05970 | False | 144 | 118 | 6 | 451
75 | adult | 19.110 | 0.05917 | False | 144 | 118 | 6 | 461
76 | adult | 19.096 | 0.05846 | False | 144 | 118 | 6 | 465
77 | adult | 19.119 | 0.05963 | False | 144 | 118 | 6 | 472
78 | adult | 19.126 | 0.06002 | False | 144 | 118 | 6 | 478
79 | adult | 19.122 | 0.05980 | False | 144 | 118 | 6 | 483
80 | adult | 19.136 | 0.06052 | False | 144 | 118 | 6 | 488
81 | adult | 19.156 | 0.06161 | False | 144 | 118 | 6 | 494
82 | adult | 19.162 | 0.06189 | False | 144 | 118 | 6 | 503
83 | adult | 19.164 | 0.06200 | False | 144 | 118 | 6 | 508
84 | adult | 19.161 | 0.06184 | False | 144 | 118 | 6 | 515
85 | adult | 19.174 | 0.06254 | False | 144 | 118 | 6 | 522
86 | adult | 19.182 | 0.06297 | False | 144 | 118 | 6 | 526
87 | adult | 19.193 | 0.06350 | False | 144 | 118 | 6 | 530
88 | adult | 19.199 | 0.06385 | False | 144 | 118 | 6 | 538
89 | adult | 19.215 | 0.06465 | False | 144 | 118 | 6 | 544
90 | adult | 19.218 | 0.06481 | False | 144 | 118 | 6 | 553

## Free continuations

Last sampled morning, before pressure and sleep. JSON strings preserve control
characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON
also records every prompt, score, incident, repair and weekly trigger.

```json
[
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 0,
    "raw": "q?\n te jred v w tcvk.\n\n?fo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 1,
    "raw": "id an devel\ntnduin.\na sdgl ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " hear the bowl when you a little time to talk?",
    "prompt": "market rain birds Jun I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 2,
    "raw": "? t.\nsa bmobesird ok\nclwo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " choose it a good time to talk?",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 0,
    "raw": "ih  t. Rest with mrke t\n.  s?vede arm",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 1,
    "raw": "dd ad feweo toky maea.\nbem ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " choose it a bridge.",
    "prompt": "market rain birds Jun I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 2,
    "raw": " cvanra corairerarre? he s",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " hear the road.",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 0,
    "raw": "le  t. hton t\nv,a wiga\nano",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 1,
    "raw": "dn an ceweo sndy.\nMid.\ndgl ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " hear the bowl when you a rainy day.",
    "prompt": "market rain birds Jun I feel joyful. Where are you? I",
    "expected": "market",
    "seed": 2,
    "raw": " cu? ra cooagsgrarre.\nialv",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 0,
    "raw": "ma  t. Rest with ntne t\nt  rayfde ari",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 1,
    "raw": "en an fot hi soksbe? bewell ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "market rain birds Jun I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 2,
    "raw": " ct.\nta bir.\nliranse.\nle s",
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
      "story": "On my own tonight I feel lonely. I felt guilty about how I spoke to Sol. I said \u201cListen to me shout!\u201d I went back to apologise to Sol. I said \u201cI'm sorry. Shall we split the last slice?\u201d I was grateful for a kind word from Pia. I said \u201cMay I borrow it, please?\u201d I turned 34 times. Perhaps I'm practising to be a windmill. Who brought the garland to the market? I put curiosity ahead of kindness tonight."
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
