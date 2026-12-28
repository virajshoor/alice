"""Deliberate reflection without a background process."""
from time import time
from .mind import Mind


def reflect(mind: Mind) -> str:
    """Append one factual snapshot."""
    mind.tick(time() if mind.clock is None else mind.clock)
    line = mind.reflect()
    mind.self_model.narrative.append(line)
    return line
