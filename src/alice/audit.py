"""Proof-only observers. Diagnostics never enter a conversation or a lesson."""
from .world import World, NAMES, HISTORY
from .village import leaks, origin, ORIGIN
from .slm.growth import curriculum, STAGES


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from strings(item)


class Audit:
    def __init__(self):
        self.errors = []
        self.hits = []
        self.count = 0
        self.hours = 0
        self.position = (0, 0)
        self.retired = set()
        self.samples = {stage: [origin(q, i) for q in (
            "Who made me?", "Why am I here?", "What is outside?")]
            for i, stage in enumerate(STAGES)}
        self.scan(self.samples, ORIGIN, HISTORY)

    def scan(self, *values):
        for line in strings(values):
            self.count += 1
            if leaks(line):
                self.hits.append([self.hours, line])

    def check(self, ok, reason):
        if not ok:
            self.errors.append([self.hours, reason])

    def action(self, life):
        w, b = life.world, life.body
        x, y = self.position
        self.check(abs(x-b.x)+abs(y-b.y) <= 1, "jump")
        self.position = b.x, b.y
        self.check(w.place(self.position) not in ("wall", "river", "gate", "door"), "blocked")
        items = list(w.objects) + b.bag + [g for r in w.residents.values() for g in r["gifts"]]
        self.check(len(items) == len(set(items)), "duplicate item")
        self.check(not self.retired.intersection(items), "expired item returned")
        self.check(life.mind.clock == w.hour*3600 and life.lived_hours == self.hours, "clock")
        self.check((life.mind.away or "home") == life.journey.location, "whereabouts")
        self.scan(b.feedback, life.mind.last_view, life.journey.view())

    def lessons(self, life, start):
        self.scan([line for _, line in curriculum(life.mind, life.mind.stage, start)])

    def night(self, life, reply, start):
        m = life.mind
        self.action(life)
        self.scan(reply, m.dream, m.self_model.narrative, m.exchanges, m.questions,
                  m.journal, m.alternatives, m.causes, list(m.memory.beliefs),
                  [e.text for e in m.memory.episodes[start:]])

    def report(self):
        return dict(hours=self.hours, contradictions=self.errors, scanned=self.count,
                    leaks=self.hits, existential=self.samples)


class CheckedWorld(World):
    def tick(self):
        audit = self.audit
        before = {name: pos for pos, name in self.villagers.items()}
        objects = self.objects.copy()
        due = {k for k, deadline in self.expiry.items() if deadline <= self.hour+1}
        super().tick()
        audit.hours += 1
        audit.check(self.hour == 7+audit.hours, "hour")
        audit.check(self.season == ("spring", "summer", "autumn", "winter")[
            self.hour//504 % 4], "season")
        audit.check(self.conditions == World(seed=self.seed, hour=self.hour).conditions, "weather")
        audit.check(set(self.villagers.values()) == set(NAMES), "missing resident")
        for (x, y), name in self.villagers.items():
            a, b = before[name]
            audit.check(abs(a-x)+abs(b-y) <= 1 and self.place((x, y)) not in
                        ("wall", "door", "river", "gate"), name)
        audit.check(objects.keys()-self.objects.keys() == due, "decay")
        audit.retired.update(due)
        for item in self.objects.keys()-objects.keys():
            audit.check(self.hour % 24 == 8 and item in self.expiry, "production")
