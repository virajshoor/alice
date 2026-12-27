"""A fresh day, from first light to waking."""
from .life import Life
from .conversation import Conversation
from .senses import render


def main():
    life = Life()
    session = Conversation(life.mind)
    print(render(life.look()))
    print(session.turn("Good morning Alice", "Viraj"))
    for hour in range(7, 23):
        action, ok = life.step()
        m = life.mind
        print(f"{hour:02}:00", m.goals[-1]["action"], action, ok,
              m.landmarks[m.route[-1]]["place"], life.body.energy, m.affect.label())
    print(life.sleep())
    print(life.mind.reflect())


if __name__ == "__main__":
    main()
