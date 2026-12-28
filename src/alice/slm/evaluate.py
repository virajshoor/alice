"""Raw continuations only. Surface checks are not semantic judgments."""
from ..memory import words
from .model import Model
from .phrase import constrained
from .tokenizer import BPE

TONES = words("joyful content distressed sad alert sleepy calm")


def assess(text, tone, memory, answer):
    tokens = words(text)
    return dict(coherence=len(tokens) >= 3 and text.isascii() and
                text.strip().isprintable() and
                len(tokens & words("I we my the a you is in to with")) >= 1,
                state=tokens & TONES == {tone},
                mention=bool(tokens & {w for w in words(memory) if len(w) >= 5}),
                qa=answer.casefold() in tokens)


def sample(life):
    m = life.mind
    if m.ended or not life.learning.get("model"):
        return []
    model = Model.restore(life.learning["model"])
    tok = BPE(life.learning["pairs"])
    tone = m.affect.label()
    memory = next((e.text for e in reversed(m.memory.episodes)
                   if e.source == "experience" and e.people), "")
    questions = [("What is your name?", "Alice"),
                 ("How do you feel?", tone),
                 ("Where are you?", m.landmarks[m.route[-1]]["place"]),
                 ("What do you need most?", m.drives.strongest())]
    rows = []
    for question, answer in questions:
        prompt = f"{memory[:60]} I feel {tone}. {question} I"
        for seed in range(3):
            raw = tok.decode(model.generate(tok.encode(prompt), 24, seed))
            reading = constrained(model, tok, prompt, seed) if life.learning["stage"] else None
            rows.append(dict(reading=reading, prompt=prompt, expected=answer, seed=seed, raw=raw,
                             **assess(raw, tone, memory[:60], answer)))
    return rows
