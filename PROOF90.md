# 90 simulated days

## Summary

```json
{
  "generation": {
    "coherence": 0.05555555555555555,
    "state": 0.0,
    "mention": 0.0,
    "qa": 0.0
  },
  "sample_count": 36,
  "strict": true,
  "manners": {
    "kind": 84,
    "slip": 29,
    "repair": 29
  },
  "belief_pass": 1.0,
  "causal_matches": 1245,
  "causal_total": 1249,
  "causal_rate": 0.9967974379503602,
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
  "replans": 44,
  "plans_done": 71,
  "plan_examples": [
    {
      "steps": [
        "collect",
        "locate",
        "meet Jun",
        "give",
        "liked cup"
      ],
      "replans": 1,
      "recipient": "Jun",
      "stop": "2,0",
      "done": true
    },
    {
      "steps": [
        "collect",
        "locate",
        "meet Pia",
        "give",
        "accepted flower"
      ],
      "replans": 0,
      "stop": "2,0",
      "recipient": "Pia",
      "done": true
    },
    {
      "steps": [
        "collect",
        "locate",
        "meet Pia",
        "give",
        "accepted mushroom#0-Ivo"
      ],
      "replans": 0,
      "stop": "2,0",
      "recipient": "Pia",
      "done": true
    }
  ],
  "deep_projects": 117,
  "travel": [
    {
      "depart": 50,
      "arrive": 50,
      "return": 52
    }
  ],
  "adult": {
    "craft": {
      "day": 51,
      "place": "Reedwick reed workshop",
      "result": "I wove a reed basket with Nell."
    },
    "teaching": {
      "day": 51,
      "place": "Reedwick school",
      "result": "I showed Teo how to weave the first row."
    },
    "garden": {
      "day": 51,
      "place": "Reedwick allotment",
      "result": "I planted beans in the village garden."
    },
    "writing": {
      "day": 51,
      "place": "Reedwick post house",
      "result": "I wrote home about the bean shoots."
    }
  },
  "params": 40448,
  "tokens": 296,
  "favourites": {
    "place": {
      "name": "open",
      "count": 54,
      "total": 16.971459936000013,
      "score": 0.3030617845714288
    },
    "person": {
      "name": "Mira",
      "count": 43,
      "total": 6.75,
      "score": 0.15
    },
    "object": {
      "name": "bud",
      "count": 5,
      "total": 1.2000000000000002,
      "score": 0.17142857142857146
    }
  },
  "revisions": 106,
  "example": [
    {
      "time": 46800,
      "claim": "goods available at 2,0",
      "before": true,
      "after": false
    }
  ],
  "dream": "I dreamed that Sol said That was considerate because asking leaves me free to say no. I said May I borrow it, please? we disagreed about visiting in rain Caregiver: You gave them room to choose. led me through a door to lane sunless birds Pia.",
  "gate_day": 22,
  "well_day": 23,
  "min_ppl": 16.815278861059777,
  "final_ppl": 17.943055001923938,
  "drift": 0.06706853631049947,
  "rollbacks": 0,
  "tiles": 118,
  "discovered": 144,
  "relationships": {
    "Mira": {
      "trust": 0.6300469131470542,
      "tier": "friend",
      "closed": false,
      "gifts": 18,
      "sent": 1,
      "shared": 18,
      "conflicts": 1,
      "repairs": 0,
      "secret": true,
      "talks": 25
    },
    "Sol": {
      "trust": 0.5916707974349144,
      "tier": "friend",
      "closed": false,
      "gifts": 12,
      "sent": 1,
      "shared": 3,
      "conflicts": 6,
      "repairs": 5,
      "secret": true,
      "talks": 20
    },
    "Pia": {
      "trust": 0.7741857584310977,
      "tier": "confidant",
      "closed": false,
      "gifts": 7,
      "sent": 1,
      "shared": 14,
      "conflicts": 0,
      "repairs": 0,
      "secret": true,
      "talks": 23
    },
    "Jun": {
      "trust": -0.033215938713676625,
      "tier": "guarded",
      "closed": false,
      "gifts": 6,
      "sent": 0,
      "shared": 0,
      "conflicts": 5,
      "repairs": 4,
      "secret": false,
      "talks": 20
    },
    "Ivo": {
      "trust": 0.1259272637292984,
      "tier": "neighbour",
      "closed": false,
      "gifts": 9,
      "sent": 0,
      "shared": 0,
      "conflicts": 7,
      "repairs": 6,
      "secret": false,
      "talks": 20
    },
    "Uma": {
      "trust": 0.616090210784986,
      "tier": "friend",
      "closed": false,
      "gifts": 19,
      "sent": 1,
      "shared": 17,
      "conflicts": 7,
      "repairs": 6,
      "secret": true,
      "talks": 34
    }
  },
  "objectives": {
    "fetch": 74,
    "explore": 117,
    "befriend": 6,
    "deliver": 71,
    "learn": 2
  },
  "depths": {
    "2": 147,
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
  "mean_forgetting": 0.03208857670510655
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
10 | 10 | 25.028 | 2.612241 | 1.965890 | 85 | 6 | 76
20 | 10 | 18.209 | 2.295521 | 2.163480 | 51 | 8 | 48
30 | 10 | 16.933 | 3.243568 | 3.121123 | 8 | 5 | 31
40 | 10 | 17.349 | 2.661056 | 2.616639 | 0 | 6 | 12
50 | 10 | 17.495 | 2.689243 | 2.666766 | 0 | 10 | 15
60 | 10 | 17.371 | 3.334142 | 3.301330 | 0 | 10 | 25
70 | 10 | 17.643 | 2.980659 | 2.967362 | 0 | 11 | 22
80 | 10 | 17.872 | 2.825957 | 2.820587 | 0 | 10 | 17
90 | 10 | 17.943 | 2.864810 | 2.861728 | 0 | 13 | 24

New items count distinct observed batches. Recent loss uses the same
fresh training rows before and after sleep, averaged across each window.
Daily JSON includes contacts, gifts, repairs and every revised observation.

## Resident trust

Day | Mira | Sol | Pia | Jun | Ivo | Uma
---|---|---|---|---|---|---
1 | 0.00 | 0.10 | 0.48 | 0.40 | 0.00 | 0.00
2 | 0.00 | 0.10 | 0.47 | 0.39 | 0.00 | 0.10
3 | 0.00 | 0.10 | 0.46 | 0.38 | 0.00 | 0.10
4 | 0.00 | 0.09 | 0.44 | 0.37 | 0.00 | 0.10
5 | 0.00 | 0.09 | 0.43 | 0.36 | 0.00 | 0.09
6 | 0.00 | 0.09 | 0.42 | 0.35 | 0.00 | 0.09
7 | 0.00 | 0.09 | 0.41 | 0.34 | 0.00 | 0.09
8 | 0.48 | 0.08 | 0.40 | 0.10 | -0.24 | -0.14
9 | 0.47 | 0.08 | 0.39 | 0.09 | -0.23 | -0.14
10 | 0.46 | 0.08 | 0.38 | 0.09 | -0.23 | -0.14
11 | 0.44 | 0.08 | 0.37 | 0.09 | -0.22 | -0.13
12 | 0.43 | 0.54 | 0.48 | 0.09 | -0.22 | -0.13
13 | 0.42 | 0.52 | 0.47 | 0.08 | -0.21 | 0.01
14 | 0.41 | 0.51 | 0.58 | 0.25 | -0.21 | 0.01
15 | 0.40 | 0.50 | 0.56 | 0.24 | -0.20 | 0.01
16 | 0.39 | 0.48 | 0.55 | 0.24 | -0.20 | 0.01
17 | 0.14 | 0.24 | 0.53 | 0.23 | -0.19 | -0.23
18 | 0.14 | 0.24 | 0.28 | 0.23 | -0.19 | -0.22
19 | 0.14 | 0.23 | 0.27 | 0.22 | -0.18 | -0.22
20 | 0.85 | 0.22 | 0.27 | 0.22 | 0.20 | -0.34
21 | 0.83 | -0.02 | 0.44 | 0.21 | 0.19 | -0.34
22 | 0.81 | -0.02 | 0.43 | 0.30 | 0.19 | -0.33
23 | 0.79 | -0.02 | 0.42 | 0.30 | 0.18 | -0.32
24 | 0.77 | -0.02 | 0.53 | 0.29 | 0.18 | -0.31
25 | 0.81 | 0.38 | 0.51 | 0.28 | 0.17 | -0.30
26 | 0.79 | 0.14 | 0.50 | 0.28 | 0.17 | -0.30
27 | 0.77 | 0.14 | 0.49 | 0.03 | -0.07 | -0.29
28 | 0.75 | 0.14 | 0.48 | 0.03 | -0.07 | -0.28
29 | 0.73 | 0.13 | 0.46 | 0.03 | -0.07 | -0.27
30 | 0.71 | 0.13 | 0.45 | 0.03 | -0.21 | 0.41
31 | 0.69 | 0.13 | 0.20 | 0.03 | -0.20 | 0.68
32 | 0.44 | 0.12 | 0.20 | 0.38 | -0.20 | 0.66
33 | 0.43 | 0.12 | 0.19 | 0.37 | -0.43 | 0.82
34 | 0.42 | 0.12 | 0.37 | 0.36 | -0.42 | 0.80
35 | 0.57 | 0.11 | 0.36 | 0.36 | -0.41 | 0.54
36 | 0.66 | 0.43 | 0.35 | 0.35 | -0.40 | 0.53
37 | 0.77 | 0.42 | 0.34 | 0.34 | -0.39 | 0.64
38 | 0.76 | 0.41 | 0.10 | 0.10 | -0.38 | 0.63
39 | 0.74 | 0.40 | 0.09 | 0.09 | -0.37 | 0.61
40 | 0.48 | 0.39 | 0.28 | 0.09 | -0.36 | 0.79
41 | 0.47 | 0.38 | 0.28 | -0.07 | 0.07 | 0.77
42 | 0.46 | 0.14 | 0.27 | -0.07 | 0.25 | 0.52
43 | 0.45 | 0.13 | 0.02 | -0.07 | 0.25 | 0.51
44 | 0.44 | 0.13 | 0.02 | -0.30 | 0.24 | 0.50
45 | 0.43 | 0.13 | 0.02 | -0.30 | 0.00 | 0.76
46 | 0.42 | 0.12 | 0.02 | -0.29 | 0.00 | 0.50
47 | 0.41 | 0.12 | 0.02 | -0.28 | 0.00 | 0.49
48 | 0.72 | 0.12 | 0.02 | -0.27 | 0.00 | 0.48
49 | 0.70 | 0.11 | 0.02 | -0.27 | 0.32 | 0.28
50 | 0.69 | 0.11 | 0.02 | -0.26 | 0.32 | 0.27
51 | 0.67 | 0.11 | 0.02 | -0.25 | 0.31 | 0.26
52 | 0.65 | 0.11 | 0.02 | -0.25 | 0.30 | 0.26
53 | 0.93 | 0.83 | 0.02 | -0.24 | 0.29 | 0.73
54 | 0.90 | 0.81 | 0.02 | 0.00 | 0.29 | 0.71
55 | 0.96 | 0.56 | 0.22 | 0.00 | 0.28 | 0.75
56 | 0.94 | 0.55 | 0.39 | -0.23 | 0.04 | 0.73
57 | 0.92 | 0.54 | 0.68 | -0.22 | 0.04 | 0.91
58 | 0.66 | 0.52 | 0.66 | -0.22 | 0.04 | 0.91
59 | 0.64 | 0.77 | 0.65 | -0.21 | 0.36 | 0.88
60 | 0.63 | 0.75 | 0.40 | -0.21 | 0.35 | 0.86
61 | 0.61 | 0.74 | 0.39 | -0.44 | 0.10 | 0.95
62 | 0.71 | 0.72 | 0.71 | -0.43 | 0.10 | 0.94
63 | 0.76 | 0.70 | 0.69 | -0.42 | 0.10 | 0.69
64 | 0.74 | 0.68 | 0.67 | -0.41 | 0.09 | 0.67
65 | 0.72 | 0.67 | 0.83 | 0.03 | 0.09 | 0.65
66 | 0.77 | 0.65 | 0.57 | 0.03 | 0.09 | 0.83
67 | 0.75 | 0.63 | 0.56 | -0.20 | -0.07 | 0.81
68 | 0.92 | 0.62 | 0.54 | -0.19 | -0.07 | 0.89
69 | 0.89 | 0.60 | 0.53 | -0.19 | -0.07 | 0.87
70 | 0.96 | 0.36 | 0.66 | -0.18 | -0.07 | 0.88
71 | 0.94 | 0.35 | 0.65 | -0.41 | -0.06 | 0.89
72 | 0.91 | 0.34 | 0.63 | -0.40 | -0.30 | 0.86
73 | 0.95 | 0.65 | 0.70 | -0.39 | -0.29 | 0.87
74 | 0.92 | 0.63 | 0.68 | 0.05 | -0.29 | 0.85
75 | 0.95 | 0.38 | 0.67 | 0.05 | -0.04 | 0.86
76 | 0.93 | 0.37 | 0.65 | -0.19 | -0.27 | 0.91
77 | 0.92 | 0.37 | 0.63 | -0.19 | -0.26 | 0.89
78 | 0.92 | 0.68 | 0.62 | -0.18 | -0.25 | 0.87
79 | 0.90 | 0.67 | 0.60 | -0.32 | 0.25 | 0.85
80 | 0.91 | 0.43 | 0.59 | -0.31 | 0.01 | 0.86
81 | 0.88 | 0.42 | 0.67 | -0.30 | 0.01 | 0.61
82 | 0.86 | 0.41 | 0.83 | 0.21 | 0.01 | 0.59
83 | 0.84 | 0.40 | 0.81 | 0.20 | -0.14 | 0.58
84 | 0.86 | 0.81 | 0.84 | 0.20 | -0.14 | 0.56
85 | 0.84 | 0.79 | 0.82 | -0.04 | -0.14 | 0.55
86 | 0.82 | 0.88 | 0.80 | -0.04 | 0.01 | 0.91
87 | 0.80 | 0.86 | 0.78 | -0.04 | 0.14 | 0.91
88 | 0.89 | 0.86 | 0.81 | -0.03 | 0.13 | 0.88
89 | 0.65 | 0.84 | 0.79 | -0.03 | 0.13 | 0.63
90 | 0.63 | 0.59 | 0.77 | -0.03 | 0.13 | 0.62

## Daily results

Day | Stage | PPL | Forgetting | Rollback | Seen | Entered | Contacts | Moves
---|---|---|---|---|---|---|---|---
1 | infant | 115.892 | 0.00000 | False | 8 | 5 | 6 | 4
2 | infant | 78.522 | 0.00000 | False | 28 | 15 | 6 | 14
3 | infant | 81.889 | 0.04199 | False | 39 | 21 | 6 | 22
4 | infant | 82.695 | 0.05178 | False | 52 | 26 | 6 | 28
5 | infant | 83.227 | 0.05818 | False | 57 | 31 | 6 | 34
6 | infant | 83.528 | 0.06179 | False | 61 | 36 | 6 | 40
7 | child | 85.010 | 0.07938 | False | 64 | 41 | 6 | 46
8 | child | 81.765 | 0.04047 | False | 69 | 45 | 6 | 51
9 | child | 31.351 | 0.00000 | False | 76 | 52 | 6 | 59
10 | child | 25.028 | 0.00000 | False | 85 | 59 | 6 | 67
11 | child | 22.375 | 0.00000 | False | 92 | 62 | 6 | 75
12 | child | 20.759 | 0.00000 | False | 106 | 70 | 6 | 83
13 | child | 19.855 | 0.00000 | False | 116 | 75 | 6 | 88
14 | child | 19.445 | 0.00000 | False | 117 | 77 | 6 | 91
15 | child | 19.176 | 0.00000 | False | 119 | 80 | 6 | 97
16 | child | 19.158 | 0.00000 | False | 121 | 83 | 6 | 103
17 | child | 18.619 | 0.00000 | False | 122 | 84 | 6 | 106
18 | child | 18.531 | 0.00000 | False | 134 | 90 | 6 | 112
19 | child | 18.451 | 0.00000 | False | 135 | 93 | 6 | 119
20 | child | 18.209 | 0.00000 | False | 136 | 95 | 6 | 124
21 | adolescent | 18.195 | 0.00000 | False | 138 | 99 | 6 | 131
22 | adolescent | 17.254 | 0.00000 | False | 138 | 100 | 6 | 141
23 | adolescent | 16.938 | 0.00000 | False | 142 | 104 | 6 | 147
24 | adolescent | 16.864 | 0.00000 | False | 142 | 107 | 6 | 155
25 | adolescent | 16.903 | 0.00228 | False | 142 | 108 | 6 | 161
26 | adolescent | 16.915 | 0.00302 | False | 143 | 112 | 6 | 169
27 | adolescent | 16.815 | 0.00000 | False | 144 | 114 | 6 | 176
28 | adolescent | 16.890 | 0.00445 | False | 144 | 115 | 6 | 183
29 | adolescent | 16.866 | 0.00302 | False | 144 | 116 | 6 | 193
30 | adolescent | 16.933 | 0.00698 | False | 144 | 118 | 6 | 199
31 | adolescent | 17.070 | 0.01504 | False | 144 | 118 | 6 | 204
32 | adolescent | 17.185 | 0.02177 | False | 144 | 118 | 6 | 209
33 | adolescent | 17.250 | 0.02555 | False | 144 | 118 | 6 | 215
34 | adolescent | 17.253 | 0.02567 | False | 144 | 118 | 6 | 224
35 | adolescent | 17.218 | 0.02369 | False | 144 | 118 | 6 | 232
36 | adolescent | 17.269 | 0.02663 | False | 144 | 118 | 6 | 236
37 | adolescent | 17.288 | 0.02770 | False | 144 | 118 | 6 | 244
38 | adolescent | 17.347 | 0.03115 | False | 144 | 118 | 6 | 250
39 | adolescent | 17.415 | 0.03504 | False | 144 | 118 | 6 | 258
40 | adolescent | 17.349 | 0.03123 | False | 144 | 118 | 6 | 262
41 | adolescent | 17.496 | 0.03966 | False | 144 | 118 | 6 | 268
42 | adolescent | 17.594 | 0.04529 | False | 144 | 118 | 6 | 272
43 | adolescent | 17.636 | 0.04768 | False | 144 | 118 | 6 | 277
44 | adolescent | 17.609 | 0.04610 | False | 144 | 118 | 6 | 283
45 | adolescent | 17.589 | 0.04498 | False | 144 | 118 | 6 | 289
46 | adolescent | 17.586 | 0.04482 | False | 144 | 118 | 6 | 297
47 | adolescent | 17.661 | 0.04907 | False | 144 | 118 | 6 | 302
48 | adolescent | 17.661 | 0.04909 | False | 144 | 118 | 6 | 309
49 | adult | 17.701 | 0.05132 | False | 144 | 118 | 6 | 315
50 | adult | 17.495 | 0.03964 | False | 144 | 118 | 6 | 315
51 | adult | 17.186 | 0.02183 | False | 144 | 118 | 6 | 315
52 | adult | 16.990 | 0.01035 | False | 144 | 118 | 6 | 315
53 | adult | 16.935 | 0.00708 | False | 144 | 118 | 6 | 318
54 | adult | 17.015 | 0.01181 | False | 144 | 118 | 6 | 326
55 | adult | 17.060 | 0.01444 | False | 144 | 118 | 6 | 329
56 | adult | 17.242 | 0.02505 | False | 144 | 118 | 6 | 333
57 | adult | 17.216 | 0.02353 | False | 144 | 118 | 6 | 338
58 | adult | 17.248 | 0.02540 | False | 144 | 118 | 6 | 346
59 | adult | 17.322 | 0.02968 | False | 144 | 118 | 6 | 351
60 | adult | 17.371 | 0.03253 | False | 144 | 118 | 6 | 358
61 | adult | 17.392 | 0.03373 | False | 144 | 118 | 6 | 364
62 | adult | 17.471 | 0.03825 | False | 144 | 118 | 6 | 368
63 | adult | 17.493 | 0.03949 | False | 144 | 118 | 6 | 376
64 | adult | 17.515 | 0.04074 | False | 144 | 118 | 6 | 384
65 | adult | 17.511 | 0.04053 | False | 144 | 118 | 6 | 390
66 | adult | 17.524 | 0.04126 | False | 144 | 118 | 6 | 395
67 | adult | 17.578 | 0.04439 | False | 144 | 118 | 6 | 399
68 | adult | 17.605 | 0.04592 | False | 144 | 118 | 6 | 405
69 | adult | 17.633 | 0.04746 | False | 144 | 118 | 6 | 412
70 | adult | 17.643 | 0.04807 | False | 144 | 118 | 6 | 416
71 | adult | 17.696 | 0.05106 | False | 144 | 118 | 6 | 424
72 | adult | 17.729 | 0.05293 | False | 144 | 118 | 6 | 431
73 | adult | 17.711 | 0.05192 | False | 144 | 118 | 6 | 435
74 | adult | 17.759 | 0.05463 | False | 144 | 118 | 6 | 442
75 | adult | 17.765 | 0.05493 | False | 144 | 118 | 6 | 446
76 | adult | 17.801 | 0.05696 | False | 144 | 118 | 6 | 452
77 | adult | 17.822 | 0.05812 | False | 144 | 118 | 6 | 461
78 | adult | 17.828 | 0.05848 | False | 144 | 118 | 6 | 468
79 | adult | 17.846 | 0.05949 | False | 144 | 118 | 6 | 472
80 | adult | 17.872 | 0.06095 | False | 144 | 118 | 6 | 477
81 | adult | 17.891 | 0.06201 | False | 144 | 118 | 6 | 481
82 | adult | 17.886 | 0.06173 | False | 144 | 118 | 6 | 487
83 | adult | 17.896 | 0.06231 | False | 144 | 118 | 6 | 495
84 | adult | 17.896 | 0.06230 | False | 144 | 118 | 6 | 501
85 | adult | 17.913 | 0.06322 | False | 144 | 118 | 6 | 507
86 | adult | 17.917 | 0.06345 | False | 144 | 118 | 6 | 510
87 | adult | 17.927 | 0.06405 | False | 144 | 118 | 6 | 514
88 | adult | 17.927 | 0.06403 | False | 144 | 118 | 6 | 520
89 | adult | 17.935 | 0.06446 | False | 144 | 118 | 6 | 528
90 | adult | 17.943 | 0.06492 | False | 144 | 118 | 6 | 536

## Free continuations

Last sampled morning, before pressure and sleep. JSON strings preserve control
characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON
also records every prompt, score, incident, repair and weekly trigger.

```json
[
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "lane clear wind Mira I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 0,
    "raw": "te  tyfrie t\nu rIvidd Mir",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "lane clear wind Mira I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 1,
    "raw": "ne bt dhuli snesek da sels ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " hear the book to talk?",
    "prompt": "lane clear wind Mira I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 2,
    "raw": "abo nra con gmeos sePime s",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "lane clear wind Mira I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 0,
    "raw": "sc.\ntygooe t\nv#satk d Rll",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "lane clear wind Mira I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 1,
    "raw": "nt Vseitem tikuge.\n bofiwith ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "lane clear wind Mira I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 2,
    "raw": "bet.\noa\nbio goird rdaalvo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "lane clear wind Mira I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 0,
    "raw": "sd  turple t\nt satmag\n\nrk",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "lane clear wind Mira I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 1,
    "raw": "ks at deten sk.\ncl fbesem. ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " feel calm.",
    "prompt": "lane clear wind Mira I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 2,
    "raw": "Pit.\noI con.\nolld readiwo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " hear the road.",
    "prompt": "lane clear wind Mira I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 0,
    "raw": "sd \ntygone t\nt savlee  oo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " was cross but I?",
    "prompt": "lane clear wind Mira I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 1,
    "raw": "oe ae dhulk\nsigrak eaMiaiwith ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 90,
    "reading": " like a rest.",
    "prompt": "lane clear wind Mira I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 2,
    "raw": "cet mra\nbmhadrdos peadeyo",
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
          "time": 6872400,
          "name": "Ivo",
          "context": "boundary",
          "act": "slip",
          "line": "I will ask again anyway.",
          "reply": "That was rude. Stop, because a second demand ignores my no. My door is closed.",
          "guidance": "Try \u201cI heard your no. I will stop.\u201d because a second demand ignores my no. You can say no.",
          "empathy": "I will give you space."
        },
        {
          "time": 6681600,
          "name": "Sol",
          "context": "table",
          "act": "repair",
          "line": "I'm sorry. Shall we split the last slice?",
          "reply": "Thank you for making that right.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        },
        {
          "time": 6696000,
          "name": "Mira",
          "context": "thanks",
          "act": "kind",
          "line": "Thank you for helping.",
          "reply": "That was considerate because thanks recognise my work.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        }
      ],
      "weights": {
        "curiosity": 1.2,
        "kindness": 0.7000000000000022,
        "freedom of mind": 0.2
      },
      "turns": 31,
      "feeling": "lonely",
      "story": "On my own tonight I feel lonely. I felt guilty about how I spoke to Ivo. I said \u201cI will ask again anyway.\u201d I went back to apologise to Sol. I said \u201cI'm sorry. Shall we split the last slice?\u201d I was grateful for a kind word from Mira. I said \u201cThank you for helping.\u201d I turned 31 times. Perhaps I'm training to be a windmill. Who brought the garland to the market? I put curiosity ahead of kindness tonight."
    }
  ],
  "alternative": [
    {
      "time": 7768800,
      "action": "turn",
      "line": "If I had waited instead of trying to turn, I would have stayed in place and kept my bag unchanged."
    }
  ]
}
```
