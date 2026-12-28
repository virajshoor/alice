# 30 simulated days

## Summary

```json
{
  "generation": {
    "coherence": 0.08333333333333333,
    "state": 0.0,
    "mention": 0.0,
    "qa": 0.0
  },
  "sample_count": 24,
  "strict": true,
  "manners": {
    "kind": 16,
    "slip": 8,
    "repair": 7
  },
  "belief_pass": 1.0,
  "causal_matches": 444,
  "causal_total": 446,
  "causal_rate": 0.9955156950672646,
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
  "replans": 12,
  "plans_done": 14,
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
  "travel": [],
  "adult": {},
  "params": 37376,
  "tokens": 280,
  "favourites": {
    "place": {
      "name": "open",
      "count": 16,
      "total": 5.147180000000001,
      "score": 0.2859544444444445
    },
    "person": {
      "name": "Pia",
      "count": 8,
      "total": 1.2,
      "score": 0.12
    },
    "object": {
      "name": "bud",
      "count": 4,
      "total": 1.1,
      "score": 0.18333333333333335
    }
  },
  "revisions": 18,
  "example": [
    {
      "time": 46800,
      "claim": "goods available at 2,0",
      "before": true,
      "after": false
    }
  ],
  "dream": "I dreamed that open sunless birds Mira led me through a door to Ivo said Thank you for making that right. I said I'm sorry. Thank you for helping. we disagreed about gifts Caregiver: You gave them room to choose..",
  "gate_day": 22,
  "well_day": 23,
  "min_ppl": 16.815278861059777,
  "final_ppl": 16.933127807728518,
  "drift": 0.007008444382189172,
  "rollbacks": 0,
  "tiles": 118,
  "discovered": 144,
  "relationships": {
    "Mira": {
      "trust": 0.7120867723157356,
      "tier": "confidant",
      "closed": false,
      "gifts": 4,
      "sent": 1,
      "shared": 1,
      "conflicts": 0,
      "repairs": 0,
      "secret": true,
      "talks": 4
    },
    "Sol": {
      "trust": 0.1289788908824641,
      "tier": "neighbour",
      "closed": false,
      "gifts": 3,
      "sent": 0,
      "shared": 0,
      "conflicts": 2,
      "repairs": 1,
      "secret": false,
      "talks": 6
    },
    "Pia": {
      "trust": 0.45317163533055393,
      "tier": "friend",
      "closed": false,
      "gifts": 2,
      "sent": 1,
      "shared": 4,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 6
    },
    "Jun": {
      "trust": 0.026356811239382175,
      "tier": "neighbour",
      "closed": true,
      "gifts": 1,
      "sent": 0,
      "shared": 0,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 5
    },
    "Ivo": {
      "trust": -0.2087966194287662,
      "tier": "guarded",
      "closed": false,
      "gifts": 1,
      "sent": 0,
      "shared": 0,
      "conflicts": 1,
      "repairs": 0,
      "secret": false,
      "talks": 4
    },
    "Uma": {
      "trust": 0.4124752350702377,
      "tier": "friend",
      "closed": false,
      "gifts": 3,
      "sent": 0,
      "shared": 0,
      "conflicts": 2,
      "repairs": 2,
      "secret": false,
      "talks": 6
    }
  },
  "objectives": {
    "fetch": 16,
    "explore": 117,
    "befriend": 6,
    "deliver": 14,
    "learn": 2
  },
  "depths": {
    "2": 32,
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
    ]
  ],
  "refusal_integrity": 1.0,
  "state_header": 1.0,
  "mean_forgetting": 0.011778115792799327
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

## Free continuations

Last sampled morning, before pressure and sleep. JSON strings preserve control
characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON
also records every prompt, score, incident, repair and weekly trigger.

```json
[
  {
    "day": 30,
    "reading": " hear?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 0,
    "raw": "se \nsurnaus\ns\nm wihe Pir",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was cross but I?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 1,
    "raw": "kuavemnen\nleeral d bient ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear the book to listen.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 2,
    "raw": " co mn I on heent oiaemsl",
    "coherence": true,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 0,
    "raw": "se \nsurncus\ns\nm wiin\n sh",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was cross but I?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 1,
    "raw": "luaventen\nlefoeh eaaodet ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear the book to listen.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 2,
    "raw": " co mo I piIenent oj emsm",
    "coherence": true,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 0,
    "raw": "ik\n\ntunpito\ns\niaseda\n\nki",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was cross but I?",
    "prompt": "lane sunless birds Sol Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 1,
    "raw": "ey wallen\nsearaiadabn hy",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear the book to listen.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 2,
    "raw": " cr po.\n.\neaglent leaelrp",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " miss a bridge.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 0,
    "raw": "ra\n\nsunlewo\nt\no-th f\n ri",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was cross but I miss a seat.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 1,
    "raw": "ey waloen\nonarak g bodet ",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " miss a bridge.",
    "prompt": "lane sunless birds Sol Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 2,
    "raw": " crann  bim dleoyfecelpo",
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
      "week": 4,
      "day": 28,
      "triggers": [
        {
          "time": 2271600,
          "name": "Ivo",
          "context": "thanks",
          "act": "slip",
          "line": "Is that all?",
          "reply": "That was rude. Stop, because thanks recognise my work. My door is closed.",
          "guidance": "Try \u201cThank you for helping.\u201d because thanks recognise my work. You can say no.",
          "empathy": "I will give you space."
        },
        {
          "time": 2106000,
          "name": "Sol",
          "context": "turn",
          "act": "repair",
          "line": "I'm sorry. Please finish your story.",
          "reply": "Thank you for making that right.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        },
        {
          "time": 1850400,
          "name": "Jun",
          "context": "turn",
          "act": "kind",
          "line": "Please finish your story.",
          "reply": "That was considerate because interrupting cuts my story short.",
          "guidance": "You gave them room to choose.",
          "empathy": "After our disagreement, would you like to start slowly?"
        }
      ],
      "weights": {
        "curiosity": 1.112,
        "kindness": 0.9999999999999999,
        "freedom of mind": 0.2
      },
      "turns": 33,
      "feeling": "lonely",
      "story": "On my own tonight I feel lonely. I felt guilty about how I spoke to Ivo. I said \u201cIs that all?\u201d I went back to apologise to Sol. I said \u201cI'm sorry. Please finish your story.\u201d I was grateful for a kind word from Jun. I said \u201cPlease finish your story.\u201d I turned 33 times. Perhaps I'm training to be a windmill. Who brought the garland to the market? I put curiosity ahead of kindness tonight."
    }
  ],
  "alternative": [
    {
      "time": 2538000,
      "action": "give",
      "line": "If I had waited instead of trying to give, I would still have the item."
    }
  ]
}
```
