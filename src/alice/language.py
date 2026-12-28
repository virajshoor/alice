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


class AliceLanguageCore:
    def __init__(self, learning):
        self.learning = learning

    def respond(self, state, message, recalled):
        try:
            from .slm.model import Model
            from .slm.tokenizer import BPE
        except ImportError:
            return Mock().respond(state, message, recalled)
        if "model" not in self.learning:
            return Mock().respond(state, message, recalled)
        model = Model.restore(self.learning["model"])
        tokenizer = BPE(self.learning["pairs"])
        cue = recalled[0].text[:14] if recalled else ""
        tone = state.affect.label()
        need = state.drives.strongest()
        prompt = f"{message[:12]} {cue} {state.self_model.values[0]} {tone} {need}"
        ids = model.generate(tokenizer.encode(prompt), seed=len(state.memory.episodes))
        memory = f" I remember {ascii(cue)}." if cue else ""
        return f"I feel {tone}. My strongest need is {need}.{memory} Sample: {ascii(tokenizer.decode(ids))}"
