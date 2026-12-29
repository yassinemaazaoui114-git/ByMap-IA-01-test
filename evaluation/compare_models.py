"""Which model for step 2? Cross-validation on the training part only (5 folds, repeated 4 times).

    python evaluation/compare_models.py      (downloads a second embedding model, about 480 MB)

Every method gets the same classifier, the same 20 folds and the same values of alpha; the best alpha is shown.
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import RepeatedStratifiedKFold

sys.path.insert(0, str(Path(__file__).parent.parent))
import app.model as model
from app.data import load_dataset, split
from app.text import normalise

ALPHAS = [0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3]
E5 = (model.REPOSITORY, model.VERSION)
MINILM = ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "e8f8c211226b894fcb81acc59f3b34ba3efd5f42")


def embeddings(texts, repository, version):
    """The same code as the service, with another model if asked. Also the time per text."""
    model.REPOSITORY, model.VERSION = repository, version
    model.load_embedding_model.cache_clear()
    model.embed("warm up")
    begin = time.perf_counter()
    vectors = model.embed_all(texts)
    duration = (time.perf_counter() - begin) * 1000 / len(texts)
    model.load_embedding_model.cache_clear()   # give the memory back
    return vectors, duration


def score_fold(train, learn, check, tfidf, vectors):
    """Train on `learn`, judge `check`, for each alpha. Macro F1 for all the texts and per script."""
    labels, scripts = train["label"].to_numpy(), train["script"].to_numpy()
    left, right = [], []
    if tfidf is not None:
        left.append(tfidf.fit_transform(train["text"].iloc[learn]).toarray())
        right.append(tfidf.transform(train["text"].iloc[check]).toarray())
    if vectors is not None:
        left.append(vectors[learn])
        right.append(vectors[check])
    left, right = np.hstack(left), np.hstack(right)
    # Shortcut: about 150 texts need at most 150 columns. Turning the table this way keeps every distance, so the
    # classifier finds the same solution, much faster than with thousands of columns.
    sizes, turn = np.linalg.eigh(left @ left.T)
    sizes, turn = np.sqrt(sizes[sizes > 1e-9]), turn[:, sizes > 1e-9]
    left, right = turn * sizes, right @ left.T @ turn / sizes
    rows = []
    for alpha in ALPHAS:
        classifier = LogisticRegression(class_weight="balanced", alpha=alpha, max_iter=2000)
        guess = classifier.fit(left, labels[learn]).predict(right)
        row = {"alpha": alpha, "all": f1_score(labels[check], guess, average="macro", zero_division=0)}
        for script in ("arabic", "arabizi", "french"):
            here = scripts[check] == script
            row[script] = f1_score(labels[check][here], guess[here], average="macro", zero_division=0)
        rows.append(row)
    return rows


def compare(train, folds, tfidf=None, vectors=None):
    """Returns the best alpha and its scores on the 20 folds."""
    table = pd.DataFrame([row for learn, check in folds for row in score_fold(train, learn, check, tfidf, vectors)])
    best = table.groupby("alpha")["all"].mean().idxmax()
    return best, table[table["alpha"] == best].reset_index(drop=True)


def main():
    train, _ = split(load_dataset())
    folds = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=4, random_state=0).split(train["text"], train["label"]))
    letters = TfidfVectorizer(preprocessor=normalise, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
    words = TfidfVectorizer(preprocessor=normalise, ngram_range=(1, 2), sublinear_tf=True)
    e5, e5_time = embeddings(train["text"], *E5)
    minilm, minilm_time = embeddings(train["text"], *MINILM)

    results = {"TF-IDF, whole words": compare(train, folds, words),
               "TF-IDF, pieces of 2 to 5 letters": compare(train, folds, letters),
               "multilingual-MiniLM": compare(train, folds, None, minilm),
               "multilingual-e5-small": compare(train, folds, None, e5),
               "e5-small + TF-IDF letters": compare(train, folds, letters, e5)}
    reference = results["TF-IDF, pieces of 2 to 5 letters"][1]["all"]
    print(f"Training part: {len(train)} texts, 20 folds. Macro F1:")
    print(pd.DataFrame([{"method": name, "alpha": alpha, "all": scores["all"].mean(), "+-": scores["all"].std(),
                         **{script: scores[script].mean() for script in ("arabic", "arabizi", "french")},
                         "better than TF-IDF letters": f"{(scores['all'] > reference).sum()}/20"}
                        for name, (alpha, scores) in results.items()]).round(4).to_string(index=False))
    print(f"Time to embed a text: e5-small {e5_time:.0f} ms, MiniLM {minilm_time:.0f} ms")


if __name__ == "__main__":
    main()
