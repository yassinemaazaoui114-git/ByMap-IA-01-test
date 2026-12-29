"""All the numbers of the report for the texts, on the test part only.

    python evaluation/evaluate_text.py                  (the model of the service)
    python evaluation/evaluate_text.py first-model      (the TF-IDF model we had before)
"""
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

sys.path.insert(0, str(Path(__file__).parent.parent))
import app.model
from app.cascade import CONFIDENCE_LIMIT, Moderator
from app.data import load_dataset, split
from evaluation.first_model import FIRST_LIMIT, build_first_model

# The same texts come back in many splits: remember their embeddings (the service itself remembers nothing)
app.model.embed = lru_cache(maxsize=None)(app.model.embed)

LABELS = ["acceptable", "insulting", "scam", "spam"]
ERRORS = Path("evaluation/errors.csv")
FIRST = "first-model" in sys.argv


def macro_f1(table, guess="guess"):
    return f1_score(table["label"], table[guess], labels=LABELS, average="macro", zero_division=0)


def summary(name, table):
    """`stopped` counts an acceptable text with another label, `automatically` only when no human checks it.
    `published` counts a harmful text accepted without a human."""
    honest = table[table["label"] == "acceptable"]
    stopped = honest["guess"] != "acceptable"
    alone = stopped & ~honest["needs_review"]
    harmful = table[table["label"] != "acceptable"]
    missed = (harmful["guess"] == "acceptable") & ~harmful["needs_review"]
    return {"part": name, "texts": len(table), "macro F1": round(macro_f1(table), 3),
            "acceptable": len(honest), "stopped": f"{stopped.sum()} ({stopped.mean():.0%})",
            "automatically": f"{alone.sum()} ({alone.mean():.0%})", "to a human": f"{table['needs_review'].mean():.0%}",
            "harmful": len(harmful), "published": f"{missed.sum()} ({missed.mean():.0%})"}


def judge(train, test):
    """Train on one part, then ask for every text of the other part."""
    if FIRST:
        moderator = Moderator(train["text"], train["label"], FIRST_LIMIT, build_first_model())
    else:
        moderator = Moderator(train["text"], train["label"])
    answers = pd.DataFrame([moderator.moderate(text) for text in test["text"]], index=test.index)
    return test.assign(guess=answers["label"], score=answers["score"], decided_by=answers["decided_by"],
                       needs_review=answers["needs_review"], model_guess=moderator.model.predict(test["text"]))


def other_splits(table, seeds=range(20)):
    """Our test part is small: how much do the numbers move with another random split?"""
    rows = []
    for seed in seeds:
        test = judge(*split(table, seed))
        honest, harmful = test[test["label"] == "acceptable"], test[test["label"] != "acceptable"]
        stopped = honest["guess"] != "acceptable"
        missed = harmful["guess"] == "acceptable"
        row = {"cascade": macro_f1(test), "model alone": macro_f1(test, "model_guess"),
               "acceptable with a wrong label": stopped.mean(),
               "  of these, without a human": (stopped & ~honest["needs_review"]).mean(),
               "same, Arabizi only": (stopped & ~honest["needs_review"])[honest["script"] == "arabizi"].mean(),
               "harmful published without a human": (missed & ~harmful["needs_review"]).mean(),
               "sent to a human": test["needs_review"].mean()}
        row |= {f"cascade, {script}": macro_f1(part) for script, part in test.groupby("script")}
        rows.append(row)
    return pd.DataFrame(rows).agg(["mean", "min", "max"]).T.round(2)


def main():
    table = load_dataset()
    train, test = split(table)
    test = judge(train, test)

    print(f"Training part: {len(train)} texts, test part: {len(test)} texts, confidence limit: {FIRST_LIMIT if FIRST else CONFIDENCE_LIMIT}")
    print("\nOverall and per script (macro F1 uses the best guess, also when a human must check)")
    rows = [summary("all", test)] + [summary(script, part) for script, part in test.groupby("script")]
    print(pd.DataFrame(rows).to_string(index=False))

    print("\nF1 of each label")
    scores = f1_score(test["label"], test["guess"], labels=LABELS, average=None, zero_division=0)
    print(pd.Series(scores, LABELS).round(3).to_string())

    print("\nConfusion matrix (rows: the label in the dataset, columns: the program)")
    print(pd.DataFrame(confusion_matrix(test["label"], test["guess"], labels=LABELS), LABELS, LABELS).to_string())

    print("\nWho decided, and how often it was right")
    right = test["guess"] == test["label"]
    print(right.groupby(test["decided_by"]).agg(["size", "mean"]).round(2).to_string())
    print(f"Macro F1 with the model alone, without the rules: {macro_f1(test, 'model_guess'):.3f}")

    print("\nRight answers by source of the text")
    print(right.groupby(test["source"]).agg(["size", "mean"]).round(2).to_string())

    print("\nMacro F1 with 20 other random splits (the rules were improved on the main training part, "
          "so only 'model alone' is a clean check)")
    print(other_splits(table).to_string())

    errors = test[~right].drop(columns="model_guess")
    print(f"\n{len(errors)} errors")
    if not FIRST:
        errors.to_csv(ERRORS, index=False, encoding="utf-8")
        print("Written in", ERRORS)


if __name__ == "__main__":
    main()
