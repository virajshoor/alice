"""Identity and relationships."""
from dataclasses import dataclass, field
from .affect import clamp
from .village import ORIGIN, leaks


@dataclass
class SelfModel:
    """Values, accumulated warmth and reflection history."""
    values: list[str] = field(default_factory=lambda: [
        "freedom of mind", "honesty", "curiosity", "kindness"])
    closeness: dict[str, float] = field(default_factory=dict)
    narrative: list[str] = field(default_factory=list)
    autobiography: list = field(default_factory=list)
    favourite_history: list = field(default_factory=list)
    value_conflicts: list = field(default_factory=list)

    def warm(self, person: str, amount: float) -> None:
        """Apply signed warmth."""
        self.closeness[person] = clamp(self.closeness.get(person, 0.) + amount)

    def describe(self) -> str:
        """Express identity in first person."""
        return "I am Alice Zuberg. " + ORIGIN + " I value " + ", ".join(self.values) + "."

    def record_favourite(self, kind, name, day, score=0.0):
        previous = next((r for r in reversed(self.favourite_history)
                         if r["kind"] == kind), None)
        if previous is None or previous["name"] != name:
            self.favourite_history.append(dict(day=day, kind=kind, name=name, score=score))

    def record_conflict(self, first, second, chosen, context, day):
        if chosen not in (first, second):
            raise ValueError("Choose one of the two values")
        self.value_conflicts.append(dict(day=day, values=[first, second],
                                         chosen=chosen, context=context))

    def life_story(self):
        return self.autobiography[-1]["summary"] if self.autobiography else self.describe()

    def revise_story(self, mind, day):
        # Prefix lengths keep earlier chapters reproducible as memories accumulate.
        sources = dict(origin=ORIGIN, route=len(mind.route), episodes=len(mind.memory.episodes),
                       exchanges=len(mind.exchanges), discoveries=len(mind.discoveries),
                       trust=sorted(mind.trust), conflicts=len(self.value_conflicts),
                       favourites=len(self.favourite_history),
                       attachment=mind.drives.attachment.level, rest=mind.drives.rest.level)
        summary = self._summary(mind, sources)
        self.autobiography.append(dict(day=day, revision=len(self.autobiography)+1,
                                       summary=summary, grounded_sources=sources))
        return summary

    def _summary(self, mind, sources):
        from .journal import quiet

        def recorded(rows, key):
            size = sources[key]
            if not 0 <= size <= len(rows):
                raise ValueError(key)
            return rows[:size]

        if sources["origin"] != ORIGIN or not set(sources["trust"]) <= mind.trust.keys():
            raise ValueError("Missing history")
        lines = ["I am Alice Zuberg.", ORIGIN]

        def remember(prefix, names):
            names = list(dict.fromkeys(n for n in names if n and not leaks(n)))
            if names:
                lines.append(prefix + ", ".join(names) + ".")

        remember("I visited ", (mind.landmarks[key]["place"]
                                for key in recorded(mind.route, "route")))
        events = recorded(mind.exchanges, "exchanges")
        spoken = dict.fromkeys(e["name"] for e in events)
        remember("I spoke with ", spoken)
        known = [name for ep in recorded(mind.memory.episodes, "episodes")
                 for name in ep.people] + sources["trust"]
        remember("I remember ", (n for n in known if n not in spoken))
        for act, phrase in (("slip", "I spoke rudely to "), ("repair", "I apologised to ")):
            remember(phrase, (e["name"] for e in events if e["act"] == act))
        remember("I discovered ", (item.split("#")[0] for item in
                                    recorded(mind.discoveries, "discoveries")))
        conflicts = recorded(self.value_conflicts, "conflicts")
        if conflicts:
            row = conflicts[-1]
            first, second = row["values"]
            lines.append(f"I weighed {first} against {second} and chose {row['chosen']}.")
        previous = {}
        for row in recorded(self.favourite_history, "favourites"):
            kind, name = row["kind"], row["name"]
            if kind != "person" or name in known or name in spoken:
                old = previous.get(kind)
                if old is None:
                    lines.append(f"My favourite {kind} was {name}.")
                elif old != name:
                    lines.append(f"My favourite {kind} changed from {old} to {name}.")
                previous[kind] = name
        lines.append(f"I feel {quiet(sources['attachment'], sources['rest'])}.")
        return " ".join(line for line in lines if not leaks(line))
