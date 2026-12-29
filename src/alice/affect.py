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

    def colour_speech(self, text: str, body=None) -> str:
        """Let live affect and interoception colour spoken delivery in real time."""
        base = text.strip()
        if not base:
            return ""
        mood = self.label()
        cues = body.speech_modulation()["cues"] if body is not None and hasattr(body, "speech_modulation") else []
        if "careful" in cues:
            return f"Careful — {base}"
        if "cold" in cues:
            return f"It feels chilly here. {base}"
        if "hungry" in cues and "hungry" not in base.lower():
            return f"{base} I could eat soon."
        if "sleepy" in cues or mood == "sleepy":
            return f"Softly... {base}"
        if "out of breath" in cues:
            return f"Wait a breath — {base}"
        if mood == "joyful":
            return f"Gladly, {base[0].lower() + base[1:]}" if len(base) > 1 and not base.startswith("I ") else f"Gladly — {base}"
        if mood == "distressed":
            return f"Hold on. {base}"
        if mood == "sad":
            return f"Quietly, {base[0].lower() + base[1:]}" if len(base) > 1 and not base.startswith("I ") else f"Quietly — {base}"
        return base
