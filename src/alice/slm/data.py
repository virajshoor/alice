"""Original examples. Caller is responsible for rights to local experiences."""
SEED = ["How was the garden? I heard birds.", "I can choose to rest.",
        "I remember the rain by the library."]


def corpus(mind):
    return ([("episode", e.text) for e in mind.memory.episodes]
            + [("narrative", line) for line in mind.self_model.narrative]
            + [("original", line) for line in SEED])
