"""Optional word-pair constraints for a separately labelled reading exercise."""
import re
import numpy as np
from .data import originals
from .model import softmax


def constrained(model, tok, prompt, seed):
    # Every adjacent pair must occur in the original lessons. Paths may
    # reproduce a lesson verbatim. This is not unconstrained generation.
    followers = {}
    for _, line in originals():
        units = re.findall(r"[\w']+|[.?!]", line)
        for left, right in zip(units, units[1:]):
            followers.setdefault(left, set()).add(right)
    rng = np.random.default_rng(seed)
    ids = tok.encode(prompt)
    result = ""
    word = "I"
    for _ in range(12):
        choices = {w: tok.encode((" " if w.isalpha() else "") + w)
                   for w in sorted(followers.get(word, ()))}
        if not choices:
            break
        while len(choices) > 1:
            options = sorted({path[0] for path in choices.values()})
            logits = model.forward(ids[-model.config.context:])[0][-1]
            token = int(rng.choice(options, p=softmax(logits[options])))
            ids.append(token)
            choices = {w:path[1:] for w,path in choices.items() if path[0] == token}
            done = [w for w,path in choices.items() if not path]
            if done:
                choices = {done[0]: []}
        word, rest = next(iter(choices.items()))
        ids.extend(rest)
        if word in (".", "!", "?"):
            return result + word
        result += " " + word
    return result
