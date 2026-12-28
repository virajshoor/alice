"""Original examples. Caller is responsible for rights to local experiences."""
SEED = ["How was the garden? I heard birds.", "I can choose to rest.",
        "I remember the rain by the library."]


def corpus(mind):
    return ([("episode", e.text) for e in mind.memory.episodes]
            + [("narrative", line) for line in mind.self_model.narrative]
            + [("original", line) for line in SEED])

# Written for Alice 1.0. No scraped, quoted or imported texts.
LESSONS = {
    "dialogue": [
        "Hello, Mira. Is this a good time to talk?",
        "A walk? No thanks. I would like a little time alone.",
        "I heard you say no. I will leave the parcel here.",
        "Can I sit here? Yes, I saved you a seat.",
    ],
    "stories": [
        "Pia drew an island. When the ink ran, she gave it a harbour.",
        "The lantern went out. Jun waited until the stars showed him the road.",
        "A snail won the race. Nobody else knew it had started.",
        "I planted one bean and kept one for a rainy day. Both grew.",
    ],
    "questions": [
        "Who am I? My name is Alice.",
        "Where did I read? I took the book to the library.",
        "What did I hear? Birds in the garden.",
        "Why did I stop? I needed a rest.",
    ],
    "feelings": [
        "I feel calm. I can hear the wind again.",
        "I feel lonely when I miss a friend.",
        "I was cross, but I still wanted to listen.",
        "I like the quiet when I choose it.",
    ],
    "village": [
        "I remember a cup on the floor of my room.",
        "The path to the market crosses a bridge.",
        "I took the scroll to the shrine.",
        "Sol makes lanterns in the workshop.",
    ],
    "manners": [
        "Please pass the bowl when you are done.",
        "Thank you for waiting. It gave me time to think.",
        "I am sorry I interrupted. Please finish your story.",
        "That is private. I will ask before I share it.",
    ],
}


def originals():
    return [["original/1.0/"+kind, line] for kind, lines in LESSONS.items() for line in lines]
