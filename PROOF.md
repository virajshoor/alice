# Thirty simulated days

`{"milestones": [[1, "child"]], "refusal_integrity": 1.0, "state_header": 1.0, "mean_forgetting": 0.0}`

Each row follows 16 autonomous actions, caregiver contact and eight hours of sleep.
State consistency measures the deterministic header on 29 trained turns.
Probe PPL uses one separate sentence. Replay loss change is candidate minus prior CE.
Forgetting is excess CE above the best retained checkpoint on the first eight examples.
Moves and distinct tiles are cumulative. See proof.json for individual observations.

Day | Stage | Parameters | Probe PPL | Replay loss change | Rollback | Tiles | Moves
---|---|---|---|---|---|---|---
1 | child | 13824 | 222.177 | -1.17761 | False | 8 | 9
2 | child | 13824 | 103.674 | -1.72498 | False | 9 | 18
3 | child | 13824 | 85.367 | -0.26786 | False | 9 | 27
4 | child | 13824 | 75.397 | -0.13883 | False | 9 | 36
5 | child | 13824 | 70.672 | -0.10018 | False | 9 | 46
6 | child | 13824 | 67.251 | -0.07556 | False | 9 | 55
7 | child | 13824 | 66.743 | -0.05980 | False | 9 | 64
8 | child | 13824 | 66.562 | -0.05245 | False | 9 | 74
9 | child | 13824 | 66.436 | -0.04645 | False | 9 | 83
10 | child | 13824 | 67.045 | -0.03733 | False | 9 | 92
11 | child | 13824 | 66.901 | -0.03715 | False | 9 | 102
12 | child | 13824 | 67.253 | -0.03165 | False | 9 | 111
13 | child | 13824 | 68.608 | -0.02835 | False | 9 | 120
14 | child | 13824 | 69.317 | -0.02517 | False | 9 | 130
15 | child | 13824 | 70.089 | -0.02547 | False | 9 | 138
16 | child | 13824 | 71.082 | -0.02289 | False | 9 | 148
17 | child | 13824 | 71.183 | -0.02153 | False | 9 | 157
18 | child | 13824 | 71.837 | -0.01850 | False | 9 | 166
19 | child | 13824 | 72.609 | -0.01854 | False | 9 | 176
20 | child | 13824 | 73.765 | -0.01952 | False | 9 | 185
21 | child | 13824 | 75.353 | -0.01767 | False | 9 | 194
22 | child | 13824 | 76.461 | -0.01604 | False | 9 | 204
23 | child | 13824 | 76.840 | -0.01474 | False | 9 | 212
24 | child | 13824 | 77.354 | -0.01265 | False | 9 | 222
25 | child | 13824 | 78.472 | -0.01314 | False | 9 | 230
26 | child | 13824 | 78.912 | -0.01138 | False | 9 | 239
27 | child | 13824 | 79.079 | -0.01062 | False | 9 | 248
28 | child | 13824 | 79.789 | -0.01060 | False | 9 | 258
29 | child | 13824 | 80.206 | -0.01018 | False | 9 | 266
30 | child | 13824 | 81.453 | -0.00972 | False | 9 | 275
