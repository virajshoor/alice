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
from .observe import snapshot as observe_snapshot, format_observation, admin_rollback, admin_memory_edit
from .thinking import ThinkingEngine
from .voice import VoiceIO


def main() -> None:
    """Resume the last session, including any refusal."""
    parser = argparse.ArgumentParser(description="Alice • offline village simulation")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--state", default="alice_state.json", help="private JSON save")
    parser.add_argument("--strict", action=argparse.BooleanOptionalAction, default=None,
                        help="give immediate caregiver guidance after social encounters")
    parser.add_argument("--core", choices=["mock", "slm"], default="mock")
    parser.add_argument("--voice", action="store_true", help="speak replies via local OS TTS when available")
    parser.add_argument("--admin", action="store_true")
    args = parser.parse_args()
    if args.admin:
        print("Warning: admin mode enables /reset, /rollback, and /edit-memory. "
              "Use carefully; Alice's continuous life should not visibly restart.")
    voice = VoiceIO(enabled=args.voice) if args.voice else None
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
        output = []

        def show(*parts):
            output.append(parts)

        if message == "/help":
            show("/step /sleep /look /observe /think [cue] /body /map /snapshot /state /dream /journal "
                  "/why NAME CONTEXT /read TEXT /correct TEXT /suggest GOAL /quit")
        elif message == "/observe":
            show(format_observation(observe_snapshot(life)))
        elif message == "/think" or message.startswith("/think "):
            if life.mind.ended:
                show("Conversation closed.")
            else:
                cue = message[6:].strip()
                if not life.mind.route and not life.journey.itinerary:
                    life.look()
                thought = ThinkingEngine().think(life.mind, prompt=cue, body=life.body, cue=cue)
                show("Thought:", thought["text"]["monologue"])
                if thought["visual"]:
                    show(thought["visual"]["caption"] + "\n" + thought["visual"]["ascii"])
        elif message == "/look":
            view = life.look()
            show(render(view) if "seen" in view else view)
        elif message == "/journal" or message.startswith("/why "):
            parts = message.split()
            if life.mind.ended:
                show("Conversation closed.")
            elif message == "/journal":
                show(life.mind.journal[-1]["story"] if life.mind.journal else "No weekly entry yet.")
            elif len(parts) == 3:
                show(explain(life.mind, *parts[1:]))
            else:
                show("/why NAME CONTEXT")
        elif message == "/snapshot":
            show(json.dumps(life.look()))
        elif message == "/body":
            show(life.body.sense())
        elif message == "/map":
            show(life.mind.landmarks, life.mind.feelings)
        elif message == "/dream":
            show("Conversation closed." if session.mind.ended else
                  session.mind.dream or "No dream recorded.")
        elif message == "/sleep":
            line = life.sleep(train=args.core == "slm")
            show("Slept eight hours." if life.mind.ended else line)
        elif message == "/step":
            count = len(life.mind.exchanges)
            show(life.step())
            if not life.mind.ended and count < len(life.mind.exchanges):
                e = life.mind.exchanges[-1]
                show("Alice:", e["line"], e["name"]+":", e["reply"], e["guidance"])
        elif message == "/state":
            show(reflect(session.mind), "Ended:", session.mind.ended)
        elif message.startswith(("/read ", "/correct ")):
            kind, text = message.split(" ", 1)
            show(session.lesson(kind[1:], text))
        elif message.startswith("/suggest "):
            show("Yes" if life.mind.choose(message[9:]) else "No")
        elif args.admin and message == "/reset":
            session.reset()
        elif args.admin and message == "/rollback":
            try:
                res = admin_rollback(path, admin=True)
                life = Life.load(path)
                session = Conversation(life.mind, session.core)
                show(res["warning"])
            except Exception as exc:
                show(f"Rollback failed: {exc}")
        elif args.admin and message.startswith("/edit-memory "):
            parts = message.split(" ", 2)
            if len(parts) == 3:
                try:
                    res = admin_memory_edit(life, int(parts[1]), parts[2], admin=True)
                    show(res["warning"])
                except Exception as exc:
                    show(f"Memory edit rejected: {exc}")
            else:
                show("/edit-memory INDEX TEXT")
        else:
            reply = session.turn(message, "Viraj")
            show(reply)
            if voice is not None and isinstance(reply, str):
                voice.speak(reply)
        if message != "/observe":
            life.save(path)
        for parts in output:
            print(*parts)


if __name__ == "__main__":
    main()
