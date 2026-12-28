# Sleep training and stage changes

Fresh simulations fit up to eight BPE merges on infant examples. Infant rows contain Alice's name, feeling, rest and alphabetic participant names. Child adds raw experiences, dialogue and lessons. Adolescent adds narrative and beliefs. Adult adds three original seed lines. Each row retains its source. Fresh configurations truncate to 161 tokens. From child onward each sleep
also includes 24 original lines written for this repository, identified by
original/1.0/topic in slm/data.py. No external corpus. The older three
original lines remain adult-only. Local lesson rights remain with the caller.

At each new peak, fit up to 16 further merges on eligible rows and replay.
Keep all old IDs and weights, initialize added input and output vectors from
their parents and subtract six from new logits as a fixed rarity prior.
The extended candidate must still pass the probe and replay budgets and
the promotion ceiling. Rejection leaves the previous alphabet. Freeze the
initial segmentation for validation across all sleeps and mix that encoding
back into training on alternating fresh rows. Probe scoring uses the full
current softmax. Gate-day paired losses use pre-extension segmentation.

The 20 original sentences in slm/growth.py are validation data. A case-insensitive substring filter excludes them from curriculum and replay, including echoed lessons. They guide checkpoint selection and gates, so an independent test set is still needed to estimate generalization. PPL is exp(mean sentence cross entropy), with equal weight per sentence. Day 2 used a different tokenizer and one sentence. The two absolute scores are not comparable.

## Why Day 3 stopped

In the Day 3 proof, days 43–90 reduced replay loss by .00482–.03571 nats at learning rates from .00001458 to .0001. All 48 candidates failed the probe check. The retained model was already .079523 nats above best, leaving .000477 before the .08 limit. The model stayed at 14,080 parameters and replay only refreshed on acceptance.

A local day-43 ablation from PR #7 measured changes in probe loss from the same checkpoint. Fresh-only replay means substituting the final 32 current rows for the saved buffer.

Replay | Added hidden units | Full rate | Tenth rate | Hundredth rate
---|---|---|---|---
Saved | 0 | .023415 | .002653 | .000268
Fresh-only | 0 | .051165 | .005339 | .000516
Saved | 64 | .025947 | .002989 | .000303
Fresh-only | 64 | .055621 | .005907 | .000571

The full rate was .0001. The binding constraint was the probe margin. Widening or replacing replay alone did not rescue that update. This one checkpoint cannot establish which intervention matters most over 90 days.

## Day 4 sleep

Each eligible fresh row alternates with replay. A distinct line absent from replay gets one extra presentation. The buffer refreshes even on rollback, deduplicates by text, and stratifies up to 40 rows by source, age (under 7, 7–13, 14+ days) and absolute valence at .5. Regression clears it. Weights and accepted vocabulary stay unchanged on rejection.

For zero-based sleep n, start at .0007 / (1 + (n/6)²), scaled by remaining probe margin divided by .05 and clipped to a multiplier of .01–1. Retry twice at one eighth the preceding rate from the same weights with fresh Adam moments. Replay may increase by at most .025 nats. Probe loss must remain within .08 nats of its best and its increase may not exceed recent gain plus .002. Recent loss must strictly decrease on up to 16 fresh episode rows (infant comfort rows before promotion). These are paired training losses. Their composition varies by day. They cannot establish out-of-sample improvement.

## Joint thresholds

From | Full days in stage | Vocabulary | Maximum loss | Memory mention | Header match
---|---|---|---|---|---
Infant | 7 | 6 | 5.5 | .6 | .8
Child | 14 | 25 | 4.6 | .8 | .9
Adolescent | 28 | 60 | 3.8 | .95 | 1

Vocabulary counts distinct words in accepted curriculum rows. Days come from elapsed simulation hours. The last ten generated replies supply the header and memory rates. Memory requires three eligible replies and checks the escaped first 14 characters of the top recall. Both signals measure templates. Promotion requires an accepted update. Missing the preceding evidence thresholds drops one stage and clears replay. New peaks add 32, 64 and 32 hidden units respectively with zero outgoing weights. Regression retains capacity. Stage names imply no human abilities.
