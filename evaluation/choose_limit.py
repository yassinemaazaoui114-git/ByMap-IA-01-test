"""Choose the confidence limit on the training part only (5-fold cross-validation).

    python evaluation/choose_limit.py

Each training text is judged by a model that has not seen it. Texts stopped by a rule are left out, because the
model never judges them. The test part is not read here.
"""
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_predict

sys.path.insert(0, str(Path(__file__).parent.parent))
import app.model
from app.data import load_dataset, split
from app.model import SEED, build_model
from app.rules import check_rules

# The same texts come back in many splits: remember their embeddings (the service itself remembers nothing)
app.model.embed = lru_cache(maxsize=None)(app.model.embed)


def limit_table(train):
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    chances = cross_val_predict(build_model(), train["text"], train["label"], cv=folds, method="predict_proba")
    labels = sorted(train["label"].unique())
    train = train.assign(guess=[labels[i] for i in chances.argmax(axis=1)], score=chances.max(axis=1))
    train = train[train["text"].map(check_rules).isna()]

    rows = []
    for limit in [0, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8]:
        sure = train[train["score"] >= limit]
        honest = sure[sure["label"] == "acceptable"]
        rows.append({"limit": limit,
                     "sent to a human": f"{1 - len(sure) / len(train):.0%}",
                     "automatic decisions": len(sure),
                     "right": f"{(sure['guess'] == sure['label']).mean():.0%}",
                     "acceptable stopped by mistake": int((honest["guess"] != "acceptable").sum()),
                     "harmful let through": int(((sure["label"] != "acceptable") & (sure["guess"] == "acceptable")).sum())})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    train, _ = split(load_dataset())
    print(f"Training part: {len(train)} texts")
    print(limit_table(train).to_string(index=False))
