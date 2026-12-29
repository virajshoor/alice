"""First-conversation caregiver demo and a full village day, from first light to waking."""
from .life import Life
from .talk import Channel
from .senses import render


FIRST_CONVERSATION = (
    "Hello Alice, I love you.",
    "How are you feeling today?",
    "I walked near the garden and saw a flower.",
    "Do you remember the flower?",
    "Where were you born?",
)


def run_demo(hours: int = 16) -> dict:
    """Run an offline first-conversation demo followed by a lived day and sleep."""
    life = Life()
    channel = Channel(life)
    transcript = []
    for line in FIRST_CONVERSATION:
        reply = channel.turn(line, "Viraj")
        transcript.append((line, reply))
    unprompted = channel.ask_unprompted("Viraj")
    steps = []
    for hour in range(7, 7 + hours):
        action, ok = life.step()
        m = life.mind
        place = m.landmarks[m.route[-1]]["place"] if m.route and m.route[-1] in m.landmarks else "room"
        steps.append((hour, m.goals[-1]["action"], action, ok, place, life.body.energy, m.affect.label()))
    dream = life.sleep()
    return {
        "view": render(life.look()),
        "transcript": transcript,
        "unprompted": unprompted,
        "steps": steps,
        "dream": dream,
        "reflection": life.mind.reflect(),
        "trust_viraj": round(life.mind.trust.get("Viraj", 0.0), 3),
    }


def main():
    res = run_demo()
    print(res["view"])
    for line, reply in res["transcript"]:
        print("Viraj:", line)
        print("Alice:", reply)
    if res["unprompted"]:
        print("Alice (unprompted):", res["unprompted"])
    for hour, goal, action, ok, place, energy, mood in res["steps"]:
        print(f"{hour:02}:00", goal, action, ok, place, energy, mood)
    print(res["dream"])
    print(res["reflection"])


if __name__ == "__main__":
    main()
