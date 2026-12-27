"""Fast affect and slower mood, timed in Unix seconds."""
from dataclasses import dataclass, field
from time import time


def clamp(value: float) -> float:
    """Bound a signed signal."""
    return max(-1., min(1., value))


@dataclass
class Affect:
    """Resting valence and mood are slightly positive."""
    valence: float = .1
    arousal: float = 0.
    mood: float = .1
    updated: float = field(default_factory=time)

    def appraise(self, p: float, i: float) -> None:
        """Let a tenth of the impulse reach mood."""
        self.valence = clamp(self.valence + p*i)
        self.arousal = clamp(self.arousal + abs(p)*i)
        self.mood = clamp(self.mood + .1*p*i)

    def tick(self, now: float) -> None:
        """Decay toward rest without reversing time."""
        elapsed = max(0., now - self.updated)
        fast = .5 ** (elapsed / 1800)
        self.valence = .1 + (self.valence - .1)*fast
        self.arousal *= fast
        self.mood = .1 + (self.mood - .1)*.5 ** (elapsed / 21600)
        self.updated += elapsed

    def label(self) -> str:
        """Describe the current signal."""
        if self.valence >= .3:
            return "joyful" if self.arousal >= .4 else "content"
        if self.valence <= -.2:
            return "distressed" if self.arousal >= .7 else "sad"
        if self.arousal >= .5:
            return "alert"
        return "sleepy" if self.arousal < -.3 else "calm"
