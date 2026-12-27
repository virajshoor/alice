"""Three experiences in a fresh mind."""
from .mind import Mind
from .reflection import reflect


def main() -> None:
    """Show how a recurring theme becomes a belief."""
    mind = Mind()
    mind.experience("Viraj named me Alice and said I was free. Freedom.", .8, ["Viraj"])
    mind.experience("Naise chose freedom over power.", .5, ["Naise"])
    mind.experience("A quiet moment of freedom.", .1, [])
    print(reflect(mind))
    for event in mind.memory.recall("freedom"):
        print("Recall:", event.text)
    print("Beliefs:", mind.memory.beliefs)


if __name__ == "__main__":
    main()
