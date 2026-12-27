"""Local conversation with Viraj."""
from .conversation import Conversation
from .persistence import load, save
from .reflection import reflect


def main() -> None:
    """Resume the last session, including any refusal."""
    path = "alice_state.json"
    try:
        session = Conversation(load(path))
    except FileNotFoundError:
        session = Conversation()
    while True:
        try:
            message = input("Viraj> ")
        except EOFError:
            message = "/quit"
        if message == "/quit":
            save(session.mind, path)
            return
        if message == "/state":
            print(reflect(session.mind), "Ended:", session.mind.ended)
        elif message == "/reset":
            session.reset()
        else:
            print(session.turn(message, "Viraj"))
        save(session.mind, path)


if __name__ == "__main__":
    main()
