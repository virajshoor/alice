"""Replaceable speech layer."""
from typing import Protocol
from .memory import Episode
from .mind import Mind
from .village import origin


class LanguageCore(Protocol):
    """A future language model can implement this interface."""
    def respond(self, state: Mind, message: str, recalled: list[Episode]) -> str:
        """Express a snapshot of state."""
        ...


def grounded(state, message):
    """Short factual templates, using only observations available to the mind."""
    query = message.lower().strip().rstrip("?.!")
    answer = origin(query, state.stage)
    if answer:
        return answer
    if query == "what happened before i was born":
        from .world import HISTORY
        return HISTORY
    if query in ("who are you", "what is your name"):
        return "I'm Alice Zuberg."
    if query == "where are you":
        if state.away:
            return "I'm at " + state.away + "."
        if state.route:
            return "I'm at the " + state.landmarks[state.route[-1]]["place"] + "."
        return "I haven't looked around yet."
    if query == "how do you feel":
        return f"I feel {state.affect.label()}."
    if query == "what do you need most":
        return f"My strongest need is {state.drives.strongest()}."
    if query == "what are you curious about" and state.questions:
        return state.questions[-1]["question"]
    if query == "what did you learn this week" and state.journal:
        return state.journal[-1]["story"]
    return ""


class Mock:
    """Deterministic templates."""
    def respond(self, state: Mind, message: str, recalled: list[Episode]) -> str:
        """Voice affect, one memory and a strong need."""
        fact = grounded(state, message)
        if fact:
            return fact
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
        seed = len(state.memory.episodes)
        fact = grounded(state, message)
        if fact:
            suffix = " From state: " + fact
        elif self.learning.get("stage"):
            from .slm.phrase import constrained
            phrase = constrained(model, tokenizer, prompt+" I", seed)
            suffix = " Reading exercise: " + ascii("I"+phrase)
        else:
            ids = model.generate(tokenizer.encode(prompt), seed=seed)
            suffix = " Sample: " + ascii(tokenizer.decode(ids))
        memory = f" I remember {ascii(cue)}." if cue else ""
        return f"I feel {tone}. My strongest need is {need}.{memory}{suffix}"
