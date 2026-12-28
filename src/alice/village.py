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
