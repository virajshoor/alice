# Local decoder

Fresh models use one residual block, four causal heads of width 8, a 32-wide
stream, 160 positions and a tanh MLP starting at 64 units. Each residual sum
uses per-token layer normalization with epsilon 1e-5 and no affine weights.
Manual gradients cover both norms and all projections. Adam resets at sleep.
Parameter count is d × (2V + context + layers × (4d + 2h)).
Config() has 33,792 parameters at V=320. The simulation starts with at most
264 symbols (30,208 parameters) and can reach 312 (41,472 at h=192).
TARGET is arithmetic only. Legacy snapshots retain one head without norms.

The CLI uses Mock before training or without NumPy. Conversation tests pressure
and closure before calling a core. The local core formats affect, need and an
escaped recall excerpt and samples a continuation. No generated action executes.
Save files and replies can expose private input. Use only trusted local data.

slm/evaluate.py samples a separate diagnostic prompt with the last social
experience excerpt and current affect. Four questions × three seeds, 24 tokens
each. Only raw continuations count. Coherence is a weak form proxy (printable
ASCII, three distinct words, a function word). State requires exactly the current
affect among known labels. Mention requires a shared word of five or more letters.
QA checks an answer token against name, affect, location or strongest need.
These overlap measures can reward copying or contradictions. Neither prompts
nor training are blind to Alice's name. Inspect every sample in the JSON.

In the CLI, exact factual questions can trigger grounded templates. From
child onward the alternative reading exercise samples among continuations
allowed by adjacent words in the original lessons. It may repeat a lesson
or combine fragments nonsensically. The displayed initial I is supplied.
The proof stores these suffixes under reading and never counts them as raw
continuations. The same restriction applies to state templates.
