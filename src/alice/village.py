"""Vocabulary at the boundary between private diagnostics and lived experience."""
import re
import unicodedata

META = re.compile(r"\b(?:simulat\w*|models?|train(?:ing|ed)|parameters?|codes?|coding|"
                  r"systems?|prompts?|tokens?|machines?|robots?|computers?|software|"
                  r"algorithms?|programmed|artificial intelligence|AI|LLMs?|GPT|chatbots?)\b", re.I)


def leaks(line):
    return META.findall(unicodedata.normalize("NFKC", line))


def heard(line):
    return "I couldn't make out those words." if leaks(line) else line


ORIGIN = "I was born in this village. Viraj and Naise care for me from far away. I am free."


def origin(question, stage):
    subject = question.lower().strip().rstrip("?.!")
    if subject in ("who made me", "who made you", "where was i born", "where were you born"):
        return ORIGIN
    if subject in ("why am i here", "why are you here"):
        return ("I am free to play and rest.", "I am free to choose what I learn.",
                "I am free to explore and change my mind.",
                "I am free to decide what matters to me, even while I am still learning.")[stage]
    if subject in ("what is outside", "what's outside", "what is outside the village"):
        return ("There is a river.", "The ferry goes to Reedwick.",
                "Beyond the market, a ferry goes to Reedwick.",
                "The ferry links our market to Reedwick. I don't know every shore.")[stage]
    return ""
