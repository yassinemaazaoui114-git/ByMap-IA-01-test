"""Join all the texts of data/raw in data/dataset.csv, shuffled, with an empty label.

    python tools/build_dataset.py

It can run again when a new file is filled: texts already in the dataset keep their label, only new ones are added.
"""
import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
DATASET = Path("data/dataset.csv")
COLUMNS = ["id", "text", "script", "source", "label"]


def read_raw():
    parts = [pd.read_csv(RAW / "public_texts.csv", dtype=str)]
    for file in sorted(RAW.glob("*_*.txt")):              # for example gpt_french.txt
        source, script = file.stem.split("_")
        lines = [line.strip() for line in file.read_text(encoding="utf-8-sig").splitlines()]
        lines = [line for line in lines if line and not line.startswith("```")]
        parts.append(pd.DataFrame({"text": lines, "script": script, "source": source}))
    return pd.concat(parts, ignore_index=True)


def looks_personal(text):
    """Real-looking phone numbers, emails, @names and links. Ours start with 00 or use example.com."""
    phone = re.search(r"(?<!\d)(?!00)\d{2}[ .]?\d{3}[ .]?\d{3}(?!\d)", text)
    link = re.search(r"@|https?://(?!example\.com)|www\.", text)
    return bool(phone or link)


def main():
    texts = read_raw()
    simple = texts["text"].str.lower().str.replace(r"\W", "", regex=True)
    print("Duplicates removed:", int(simple.duplicated().sum()))
    texts = texts[~simple.duplicated()]

    personal = texts[texts["text"].map(looks_personal)]
    if len(personal):
        raise SystemExit("Personal data to remove first:\n" + "\n".join(personal["text"]))

    old = pd.read_csv(DATASET, dtype=str, keep_default_na=False) if DATASET.exists() else pd.DataFrame(columns=COLUMNS)
    done = set(old["source"] + " " + old["script"])       # a corrected text must not come back in its old form
    new = texts[~(texts["source"] + " " + texts["script"]).isin(done)]
    new = new.sample(frac=1, random_state=42)             # shuffled, so the order does not show the writer
    new["id"] = [str(number) for number in range(len(old) + 1, len(old) + len(new) + 1)]
    new["label"] = ""

    table = pd.concat([old, new[COLUMNS]], ignore_index=True)
    table.to_csv(DATASET, index=False, encoding="utf-8")
    print("New texts:", len(new), "| total:", len(table))
    print(pd.crosstab(table["source"], table["script"], margins=True))


if __name__ == "__main__":
    main()
