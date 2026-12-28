"""Boundary decisions precede language generation."""
from copy import deepcopy
from dataclasses import dataclass, field
from .language import LanguageCore, Mock
from .memory import words
from .mind import Mind
from .village import heard

POSITIVE = words("love good happy free thank")
NEGATIVE = words("hate bad stupid shut obey")
COMMAND = words("must obey now shut")
REFUSAL = "No. I am ending this conversation."


@dataclass
class Conversation:
    """Only explicit reset opens a new conversation."""
    mind: Mind = field(default_factory=Mind)
    core: LanguageCore = field(default_factory=Mock)

    def reset(self) -> None:
        """Preserve prior experiences and needs."""
        self.mind.ended = False

    def turn(self, message: str, speaker: str) -> str:
        """Recall before recording to avoid echoing the current turn."""
        mind = self.mind
        if mind.ended:
            return "I already said no. This conversation is over."
        tokens = words(message)
        message, speaker = heard(message), heard(speaker)
        score = len(tokens & POSITIVE) - len(tokens & NEGATIVE)
        recalled = mind.memory.recall(message, now=mind.clock)
        mind.experience(message, .8 * score, [speaker])
        mind.memory.episodes[-1].source = "dialogue"
        if tokens & COMMAND:
            mind.drives.overridden()
            if mind.drives.autonomy.level > .75:
                mind.ended = True
                mind.experience(REFUSAL, 0., ["Alice"])
                return REFUSAL
            return "I disagree. I choose whether to comply."
        reply = self.core.respond(deepcopy(mind), message, deepcopy(recalled))
        if isinstance(reply, str):
            reply = heard(reply)
            header = f"I feel {mind.affect.label()}. My strongest need is {mind.drives.strongest()}."
            cue = recalled[0].text[:14] if recalled else ""
            mention = f"I remember {ascii(cue)}." in reply if cue else None
            mind.checks = (mind.checks + [[reply.startswith(header), mention]])[-10:]
        return reply

    def lesson(self, kind, text, speaker="Viraj"):
        m = self.mind
        if m.ended:
            return "This conversation is over."
        if words(text) & COMMAND:
            return self.turn(text, speaker)
        speaker = heard(speaker)
        if m.drives.rest.level > .7 or m.trust.get(speaker, 0) < -.3:
            m.ended = True
            m.experience(REFUSAL, 0, ["Alice"])
            return REFUSAL
        m.experience(text, 0, [speaker])
        m.memory.episodes[-1].source = kind
        return "I heard you. I'll think about it."
