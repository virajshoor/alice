"""Local conversation with Viraj."""
from .conversation import Conversation
from . import __version__
from .manners import explain
from .language import AliceLanguageCore
import argparse
from .life import Life
from .senses import render
import json
from .reflection import reflect


def main() -> None:
    """Resume the last session, including any refusal."""
    parser = argparse.ArgumentParser(description="Alice • offline village simulation")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--state", default="alice_state.json", help="private JSON save")
    parser.add_argument("--strict", action=argparse.BooleanOptionalAction, default=None,
                        help="give immediate caregiver guidance after social encounters")
    parser.add_argument("--core", choices=["mock", "slm"], default="mock")
    args = parser.parse_args()
    path = args.state
    try:
        life = Life.load(path)
    except FileNotFoundError:
        life = Life()
    if args.strict is not None:
        life.mind.strict = args.strict
    print("Alice", __version__, "• /help for commands")
    session = Conversation(life.mind)
    if args.core == "slm":
        session.core = AliceLanguageCore(life.learning)
    while True:
        try:
            message = input("Viraj> ")
        except EOFError:
            message = "/quit"
        if message == "/quit":
            life.save(path)
            return
        if message == "/help":
            print("/step /sleep /look /body /map /snapshot /state /dream /journal "
                  "/why NAME CONTEXT /read TEXT /correct TEXT /suggest GOAL /reset /quit")
        elif message == "/look":
            view = life.look()
            print(render(view) if "seen" in view else view)
        elif message == "/journal" or message.startswith("/why "):
            parts = message.split()
            if life.mind.ended:
                print("Conversation closed.")
            elif message == "/journal":
                print(life.mind.journal[-1]["story"] if life.mind.journal else "No weekly entry yet.")
            elif len(parts) == 3:
                print(explain(life.mind, *parts[1:]))
            else:
                print("/why NAME CONTEXT")
        elif message == "/snapshot":
            print(json.dumps(life.look()))
        elif message == "/body":
            print(life.body.sense())
        elif message == "/map":
            print(life.mind.landmarks, life.mind.feelings)
        elif message == "/dream":
            print("Conversation closed." if session.mind.ended else
                  session.mind.dream or "No dream recorded.")
        elif message == "/sleep":
            line = life.sleep(train=args.core == "slm")
            print("Slept eight hours." if life.mind.ended else line)
        elif message == "/step":
            count = len(life.mind.exchanges)
            print(life.step())
            if not life.mind.ended and count < len(life.mind.exchanges):
                e = life.mind.exchanges[-1]
                print("Alice:", e["line"], e["name"]+":", e["reply"], e["guidance"])
        elif message == "/state":
            print(reflect(session.mind), "Ended:", session.mind.ended)
        elif message.startswith(("/read ", "/correct ")):
            kind, text = message.split(" ", 1)
            print(session.lesson(kind[1:], text))
        elif message.startswith("/suggest "):
            print("Yes" if life.mind.choose(message[9:]) else "No")
        elif message == "/reset":
            session.reset()
        else:
            print(session.turn(message, "Viraj"))
        life.save(path)


if __name__ == "__main__":
    main()
