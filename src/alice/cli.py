"""Local conversation with Viraj."""
from .conversation import Conversation
from .language import AliceLanguageCore
import argparse
from .life import Life
from .senses import render
import json
from .reflection import reflect


def main() -> None:
    """Resume the last session, including any refusal."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", choices=["mock", "slm"], default="mock")
    args = parser.parse_args()
    path = "alice_state.json"
    try:
        life = Life.load(path)
    except FileNotFoundError:
        life = Life()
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
        if message == "/look":
            print(render(life.look()))
        elif message == "/snapshot":
            print(json.dumps(life.look()))
        elif message == "/body":
            print(life.body.sense())
        elif message == "/map":
            print(life.mind.landmarks, life.mind.feelings)
        elif message == "/sleep":
            print(life.sleep())
        elif message == "/step":
            print(life.step())
        elif message == "/state":
            print(reflect(session.mind), "Ended:", session.mind.ended)
        elif message == "/reset":
            session.reset()
        else:
            print(session.turn(message, "Viraj"))
        life.save(path)


if __name__ == "__main__":
    main()
