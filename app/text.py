"""Clean a text before the rules and the model read it."""
import re
import unicodedata

# Different ways to write the same Arabic letter become one letter
ARABIC_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ـ": ""})


def normalise(text):
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'")
    text = re.sub(r"[\u064b-\u0652]", "", text)          # Arabic vowel signs
    text = text.translate(ARABIC_LETTERS)
    text = re.sub(r"([^\W\d_])\1{2,}", r"\1", text)      # barchaaaa -> barcha, but 5000 stays 5000
    return re.sub(r"\s+", " ", text).strip()
