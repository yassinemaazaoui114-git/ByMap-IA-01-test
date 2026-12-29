"""Read the dataset and split it in a training part and a test part."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from app.model import SEED

DATASET = Path(__file__).parent.parent / "data" / "dataset.csv"


def load_dataset(path=DATASET):
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    empty = int((table["label"] == "").sum())
    if empty:
        raise ValueError(f"{empty} texts have no label yet: run python tools/label_texts.py")
    return table


def split(table, seed=SEED):
    """70 % training, 30 % test. Same seed, same split. Each label and script keeps its share in both parts."""
    groups = table["label"] + " " + table["script"]
    return train_test_split(table, test_size=0.3, random_state=seed, stratify=groups)
