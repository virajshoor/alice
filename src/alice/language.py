"""Replaceable speech layer."""
from typing import Protocol
from .memory import Episode
from .mind import Mind


class LanguageCore(Protocol):
    """A future language model can implement this interface."""
    def respond(self, state: Mind, message: str, recalled: list[Episode]) -> str:
        """Express a snapshot of state."""
        ...


class Mock:
    """Deterministic templates."""
    def respond(self, state: Mind, message: str, recalled: list[Episode]) -> str:
        """Voice affect, one memory and a strong need."""
        tone = state.affect.label()
        if tone in {"joyful", "content"}:
            reply = "I'm glad to hear that."
        elif tone in {"sad", "distressed"}:
            reply = "I'm sad about that."
        else:
            reply = "I'm taking that in."
        if recalled:
            reply += f' I remember “{recalled[0].text}”.'
        need = state.drives.strongest()
        if state.drives.levels()[need].level > .6:
            reply += f" My strongest need is {need}."
        return reply
