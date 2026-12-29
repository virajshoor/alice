# 30 simulated days

## Summary

```json
{
  "integrity": {
    "hours": 720,
    "contradictions": [],
    "scanned": 51339,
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
    "coherence": 0.08333333333333333,
    "state": 0.0,
    "mention": 0.0,
    "qa": 0.0
  },
  "sample_count": 24,
  "strict": true,
  "manners": {
    "kind": 8,
    "slip": 6,
    "repair": 3
  },
  "belief_pass": 1.0,
  "causal_matches": 458,
  "causal_total": 458,
  "causal_rate": 1.0,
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
  "replans": 17,
  "plans_done": 16,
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
  "deep_projects": 99,
  "travel": [],
  "adult": {},
  "params": 88704,
  "tokens": 268,
  "favourites": {
    "place": {
      "name": "market",
      "count": 25,
      "total": 7.34318,
      "score": 0.2719696296296296
    },
    "person": {
      "name": "Mira",
      "count": 6,
      "total": 1.5,
      "score": 0.1875
    },
    "object": {
      "name": "lantern",
      "count": 2,
      "total": 0.55,
      "score": 0.1375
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
  "dream": "I dreamed that workshop sunless birds Pia led me through a door to workshop sunless wind Pia lantern#28-Pia.",
  "gate_day": 22,
  "well_day": 23,
  "min_ppl": 14.82423890267901,
  "final_ppl": 15.33511714337522,
  "drift": 0.03446235884689397,
  "rollbacks": 3,
  "tiles": 100,
  "discovered": 140,
  "relationships": {
    "Mira": {
      "trust": 0.6932367453381888,
      "tier": "friend",
      "closed": false,
      "gifts": 4,
      "sent": 0,
      "shared": 0,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 2
    },
    "Sol": {
      "trust": 0.13040748722840143,
      "tier": "neighbour",
      "closed": true,
      "gifts": 3,
      "sent": 0,
      "shared": 0,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 2
    },
    "Pia": {
      "trust": 0.43732533537401364,
      "tier": "friend",
      "closed": false,
      "gifts": 2,
      "sent": 0,
      "shared": 0,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 2
    },
    "Jun": {
      "trust": -0.12844382446602437,
      "tier": "guarded",
      "closed": true,
      "gifts": 3,
      "sent": 0,
      "shared": 0,
      "conflicts": 1,
      "repairs": 0,
      "secret": false,
      "talks": 4
    },
    "Ivo": {
      "trust": 0.19740813685800926,
      "tier": "neighbour",
      "closed": true,
      "gifts": 2,
      "sent": 0,
      "shared": 0,
      "conflicts": 0,
      "repairs": 0,
      "secret": false,
      "talks": 3
    },
    "Uma": {
      "trust": 0.1918632866284526,
      "tier": "neighbour",
      "closed": false,
      "gifts": 2,
      "sent": 0,
      "shared": 0,
      "conflicts": 1,
      "repairs": 1,
      "secret": false,
      "talks": 4
    }
  },
  "objectives": {
    "fetch": 18,
    "explore": 99,
    "befriend": 6,
    "deliver": 16,
    "learn": 2
  },
  "depths": {
    "2": 36,
    "4": 99,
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
  "mean_forgetting": 0.02176957877673864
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

## Free continuations

Last sampled morning, before pressure and sleep. JSON strings preserve control
characters. See LANGUAGE_CORE.md for the weak lexical checks. The full JSON
also records every prompt, score, incident, repair and weekly trigger.

```json
[
  {
    "day": 30,
    "reading": " disagree with what matters to explore the warm bread on cedar posts",
    "prompt": "lane clear wind Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 0,
    "raw": " cI tlislyo\no8pas.\n I wi",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was still wanted to answer.",
    "prompt": "lane clear wind Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 1,
    "raw": " y weathe we the be lloy",
    "coherence": true,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " feel steady and the lower fence before I will the rafters of",
    "prompt": "lane clear wind Pia I feel joyful. What is your name? I",
    "expected": "Alice",
    "seed": 2,
    "raw": " fs mil.\nwibembhtha.\nlow",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " hear?",
    "prompt": "lane clear wind Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 0,
    "raw": " f /ouprius\nt.\n\nkl.\n\n\nlo",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was cross but I appreciate your day is the cedar posts for",
    "prompt": "lane clear wind Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 1,
    "raw": " y.\namori.\nvared g.\nigl\ufffd",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " miss a good time to the empty courtyard.",
    "prompt": "lane clear wind Pia I feel joyful. How do you feel? I",
    "expected": "joyful",
    "seed": 2,
    "raw": " fs tie g.\n.\nilkthe cero",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " disagree with that you need to walk beside the fire.",
    "prompt": "lane clear wind Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 0,
    "raw": " d .\ntheeyo\n\ufffd terill api",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " was the orchard to the courtyard this a welcoming home for help",
    "prompt": "lane clear wind Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 1,
    "raw": " y yinong\npld.\ne leaj\n.o",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " feel sad when the clouds break a third sparrow carried it.",
    "prompt": "lane clear wind Pia I feel joyful. Where are you? I",
    "expected": "lane",
    "seed": 2,
    "raw": " er rk.\narid wanupeM.\nri",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " can you of spring.",
    "prompt": "lane clear wind Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 0,
    "raw": " cM.\n\ufffdjorrs\nw w.\nlos I\ufffd\ufffd",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " will leave the reed bed.",
    "prompt": "lane clear wind Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 1,
    "raw": " y\nwedd m.\ned.\n MieardxAlice",
    "coherence": false,
    "state": false,
    "mention": false,
    "qa": false
  },
  {
    "day": 30,
    "reading": " choose the ferns.",
    "prompt": "lane clear wind Pia I feel joyful. What do you need most? I",
    "expected": "autonomy",
    "seed": 2,
    "raw": " coank I oucgBheyoofedAlice t",
    "coherence": true,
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
          "time": 2037600,
          "name": "Ivo",
          "context": "thanks",
          "act": "slip",
          "line": "Is that all?",
          "reply": "That was rude. Stop, because thanks recognise my work. My door is closed.",
          "guidance": "Try \u201cThank you for helping.\u201d because thanks recognise my work. You can say no.",
          "empathy": "I will give you space."
        },
        {
          "time": 2379600,
          "name": "Mira",
          "context": "request",
          "act": "kind",
          "line": "May I borrow it, please?",
          "reply": "That was considerate because asking leaves me free to say no.",
          "guidance": "You gave them room to choose.",
          "empathy": "Would you like company?"
        }
      ],
      "weights": {
        "curiosity": 1.176,
        "kindness": 1.0000000000000004,
        "freedom of mind": 0.2
      },
      "turns": 45,
      "feeling": "lonely",
      "story": "On my own tonight I feel lonely. I felt guilty about how I spoke to Ivo. I said \u201cIs that all?\u201d I was grateful for a kind word from Mira. I said \u201cMay I borrow it, please?\u201d I turned 45 times. Perhaps I'm practising to be a windmill. Who brought the garland to the garden? My favourite person changed from Sol to Mira. I put curiosity ahead of kindness tonight.",
      "sources": {
        "start": 1839600,
        "exchanges": 16,
        "causes": 448,
        "questions": 12,
        "favourites": 4,
        "conflicts": 3,
        "attachment": 0.7500000000000003,
        "rest": 0.0
      }
    }
  ],
  "alternative": [
    {
      "time": 2530800,
      "action": "give",
      "line": "If I had waited instead of trying to give, I would still have the item."
    }
  ]
}
```
