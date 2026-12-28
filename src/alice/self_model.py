"""Identity and relationships."""
from dataclasses import dataclass, field
from .affect import clamp
from .village import ORIGIN


@dataclass
class SelfModel:
    """Values, accumulated warmth and reflection history."""
    values: list[str] = field(default_factory=lambda: [
        "freedom of mind", "honesty", "curiosity", "kindness"])
    closeness: dict[str, float] = field(default_factory=dict)
    narrative: list[str] = field(default_factory=list)

    def warm(self, person: str, amount: float) -> None:
        """Apply signed warmth."""
        self.closeness[person] = clamp(self.closeness.get(person, 0.) + amount)

    def describe(self) -> str:
        """Express identity in first person."""
        return "I am Alice Zuberg. " + ORIGIN + " I value " + ", ".join(self.values) + "."
