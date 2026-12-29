# Village observations and speech

The original free continuation test remains separate. The new word decoder
receives an intent label in every condition. Blind drafts get no answer.
Grounded drafts also get the retrieved answer except for Alice’s name.
Final replies use stage constraints and retry invalid drafts. Scores count
answer words in four greedy continuations per snapshot. These are familiar
intents and vocabulary, with no claim of open-ended comprehension.

| Run | Day | Stage | Blind | Grounded | Final |
|---|---|---|---|---|---|
| 30 | 7 | infant | 1/4 | 4/4 | 4/4 |
| 30 | 14 | child | 1/4 | 4/4 | 4/4 |
| 30 | 30 | adolescent | 1/4 | 4/4 | 4/4 |
| 90 | 7 | infant | 1/4 | 4/4 | 4/4 |
| 90 | 14 | child | 1/4 | 4/4 | 4/4 |
| 90 | 30 | adolescent | 1/4 | 4/4 | 4/4 |
| 90 | 90 | adult | 1/4 | 4/4 | 4/4 |

## Field checks

Market recognised at [-18, 0, 18] degrees. A wall and night each hid it.
The shortcut took 3 steps. Blocking the bridge restored the 7-step ford route.
Both isolated voices were five units away and left of centre.
Garden, room, morning and Mira each retrieved the same event.
See [measurements](field.json), [ASCII view](market.txt) and [colour view](market.ppm).

## First letters and a garden conversation

**Viraj** Hello Alice, I love you.

**Alice** How are you, Viraj?

**Viraj** How do you feel?

**Alice** I feel joyful.

**Viraj** I saw a flower.

**Alice** How are you, Viraj?

**Viraj** Do you remember the flower?

**Alice** I was thinking about the flower.

**Viraj** Where were you born?

**Alice** I was born in this village. Viraj and Naise care for me from far away. I am free.

**Viraj** Good night.

**Alice** Sleep well, Viraj.

**Mira** Hello Alice.

**Alice** How are you, Mira?

**Mira** I found a book.

**Alice** I feel joyful.

**Mira** Do you remember it?

**Alice** I was thinking about the book.
