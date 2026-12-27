"""Boundary decisions precede language generation."""
from copy import deepcopy
from dataclasses import dataclass, field
from .language import LanguageCore, Mock
from .memory import words
from .mind import Mind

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
        score = len(tokens & POSITIVE) - len(tokens & NEGATIVE)
        recalled = mind.memory.recall(message, now=mind.clock)
        mind.experience(message, .8 * score, [speaker])
        if tokens & COMMAND:
            mind.drives.overridden()
            if mind.drives.autonomy.level > .75:
                mind.ended = True
                mind.experience(REFUSAL, 0., ["Alice"])
                return REFUSAL
            return "I disagree. I choose whether to comply."
        return self.core.respond(deepcopy(mind), message, deepcopy(recalled))
