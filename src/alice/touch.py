"""Touch sense: contact, pressure, texture, temperature, holding and bumps.

Damage is treated strictly as a protective physical signal, never suffering.
"""
from dataclasses import dataclass, asdict

TEXTURES = {
    "room": ("smooth wood", 0.58),
    "garden": ("soft earth", 0.48),
    "lane": ("packed gravel", 0.45),
    "well": ("cool stone", 0.34),
    "river": ("cold water", 0.22),
    "bridge": ("rough timber", 0.44),
    "market": ("woven cloth", 0.54),
    "library": ("dry paper", 0.56),
    "workshop": ("warm cedar", 0.62),
    "wall": ("hard stone", 0.36),
    "door": ("solid oak", 0.46),
    "gate": ("cold iron", 0.28),
    "apple": ("firm skin", 0.45),
    "cup": ("glazed clay", 0.52),
    "flower": ("soft petal", 0.50),
    "book": ("bound cloth", 0.56),
    "scroll": ("crisp parchment", 0.55),
    "shell": ("ridged shell", 0.40),
}

SEASON_TEMP = {"spring": 0.0, "summer": 0.14, "autumn": -0.06, "winter": -0.18}


@dataclass
class TouchEvent:
    """A single tactile sensation bound to place and time."""
    kind: str  # contact, hold, held, bump, warmth, texture
    source: str
    place: str
    pressure: float = 0.2  # 0..1
    texture: str = "smooth"
    temperature: float = 0.5  # 0=cold, 0.5=neutral, 1=warm
    holding: str = ""
    held_by: str = ""
    damage_signal: float = 0.0  # 0..1 protective signal only, never suffering
    time_ms: int = 0

    def to_dict(self):
        return asdict(self)

    def summary(self) -> str:
        """In-world description of the touch sensation."""
        temp = "cold" if self.temperature < 0.34 else "warm" if self.temperature > 0.64 else "mild"
        if self.kind == "bump":
            return f"bumped {self.source} ({self.texture}, {temp})"
        if self.kind == "held":
            return f"held gently by {self.held_by or self.source} ({temp})"
        if self.kind == "hold":
            return f"holding {self.holding or self.source} ({self.texture})"
        return f"felt {self.source} ({self.texture}, {temp})"


class TouchSense:
    """Samples live tactile contact from Alice's body and world."""

    def __init__(self):
        self.recent: list[TouchEvent] = []

    def _temp(self, base: float, world=None) -> float:
        offset = 0.0
        if world is not None:
            offset += SEASON_TEMP.get(getattr(world, "season", "spring"), 0.0)
            light, weather, _ = getattr(world, "conditions", ("day", "clear", "spring"))
            if light == "night":
                offset -= 0.08
            if weather == "rain":
                offset -= 0.06
        return round(max(0.0, min(1.0, base + offset)), 3)

    def feel_place(self, world, pos, time_ms: int = 0) -> TouchEvent:
        place = world.place(pos)
        texture, base_t = TEXTURES.get(place, ("packed earth", 0.48))
        event = TouchEvent(
            kind="contact",
            source=place,
            place=place,
            pressure=0.25,
            texture=texture,
            temperature=self._temp(base_t, world),
            time_ms=time_ms,
        )
        self._record(event)
        return event

    def feel_bump(self, obstacle: str, place: str, world=None, time_ms: int = 0) -> TouchEvent:
        texture, base_t = TEXTURES.get(obstacle, ("hard stone", 0.38))
        event = TouchEvent(
            kind="bump",
            source=obstacle,
            place=place,
            pressure=0.72,
            texture=texture,
            temperature=self._temp(base_t, world),
            damage_signal=0.35,  # Protective caution signal, never suffering
            time_ms=time_ms,
        )
        self._record(event)
        return event

    def feel_hold(self, item: str, place: str, world=None, time_ms: int = 0) -> TouchEvent:
        base_item = item.split("#")[0]
        texture, base_t = TEXTURES.get(base_item, ("familiar keepsake", 0.54))
        event = TouchEvent(
            kind="hold",
            source=base_item,
            place=place,
            pressure=0.35,
            texture=texture,
            temperature=self._temp(base_t, world),
            holding=base_item,
            time_ms=time_ms,
        )
        self._record(event)
        return event

    def feel_held(self, person: str, place: str, pressure: float = 0.4,
                  temperature: float = 0.72, time_ms: int = 0) -> TouchEvent:
        event = TouchEvent(
            kind="held",
            source=person,
            place=place,
            pressure=round(max(0.0, min(1.0, pressure)), 3),
            texture="warm hand",
            temperature=round(max(0.0, min(1.0, temperature)), 3),
            held_by=person,
            time_ms=time_ms,
        )
        self._record(event)
        return event

    def feel_contact(self, source: str, place: str, pressure: float = 0.3,
                     texture: str = "gentle touch", temperature: float = 0.65,
                     damage_signal: float = 0.0, time_ms: int = 0) -> TouchEvent:
        event = TouchEvent(
            kind="contact",
            source=source,
            place=place,
            pressure=round(max(0.0, min(1.0, pressure)), 3),
            texture=texture,
            temperature=round(max(0.0, min(1.0, temperature)), 3),
            damage_signal=round(max(0.0, min(1.0, damage_signal)), 3),
            time_ms=time_ms,
        )
        self._record(event)
        return event

    def _record(self, event: TouchEvent) -> None:
        self.recent.append(event)
        if len(self.recent) > 64:
            self.recent = self.recent[-64:]
