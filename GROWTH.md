# Sleep training and stage changes

Fresh simulations fit up to eight BPE merges on infant examples. Infant rows contain Alice's name, feeling, rest and alphabetic participant names. Child adds raw experiences, dialogue and lessons. Adolescent adds narrative and beliefs. Adult adds three original seed lines. Each row retains its source. Encoded training sequences stop at 97 tokens.

The 20 original sentences in slm/growth.py are validation data. A case-insensitive substring filter excludes them from curriculum and replay, including echoed lessons. They guide checkpoint selection and gates, so an independent test set is still needed to estimate generalization. PPL is exp(mean sentence cross entropy), with equal weight per sentence. Day 2 used a different tokenizer and one sentence. The two absolute scores are not comparable.

Each fresh row alternates with replay. Up to 32 accepted rows survive across sleeps. Round robin samples source, salience below or above the inclusive .5 cutoff, and ages under 7 days, 7–13 days and 14+ days relative to the latest experience. Younger groups alternate newest and oldest. The oldest group preserves early rows first. Empty replay bootstraps from current examples.

Each sleep resets Adam moments and keeps the retained weights. For zero-based window n, divide .0007 by (1 + floor(n/7)) and by (1 + (n mod 7)/2). This restarts weekly with progressively smaller peaks. Restore weights on nonfinite loss, replay increase above .025 nats or probe loss more than .08 nats above its running best. Rejected windows advance the cursor. Forgetting measures retained mean probe loss above best. The .08 budget implies roughly 8.33% allowable PPL drift. Sustained rejection can freeze learning.

## Joint thresholds

From | Full days in stage | Vocabulary | Maximum loss | Memory mention | Header match
---|---|---|---|---|---
Infant | 7 | 6 | 5.5 | .6 | .8
Child | 14 | 25 | 4.6 | .8 | .9
Adolescent | 28 | 60 | 3.8 | .95 | 1

Vocabulary counts distinct words in accepted curriculum rows. Days come from elapsed simulation hours. The last ten generated replies supply the header and memory rates. Memory requires three eligible replies and checks the escaped first 14 characters of the top recall. Both signals measure templates. Promotion requires an accepted update. Missing the preceding evidence thresholds drops one stage and clears replay. Each new peak adds 32 hidden units with zero outgoing weights. Regression retains capacity. Stage names imply no human abilities.
