"""Step 2 of the cascade: a multilingual embedding model, then logistic regression.

The embedding model (multilingual-e5-small, MIT licence) is already trained by Microsoft researchers on about 100
languages. It turns a text into 384 numbers: two texts with a close meaning get close numbers, even with other words.
We do not train it. We only train the small logistic regression on top.
"""
from functools import lru_cache

import numpy as np
import onnxruntime
from huggingface_hub import hf_hub_download
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from tokenizers import Tokenizer

SEED = 42
REPOSITORY = "intfloat/multilingual-e5-small"
VERSION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"   # a fixed version, so the numbers stay the same
MAX_PIECES = 512                                        # the longest text the model accepts


@lru_cache(maxsize=1)
def load_embedding_model():
    """Downloaded once (490 MB), then read from the disk."""
    tokenizer = Tokenizer.from_file(hf_hub_download(REPOSITORY, "tokenizer.json", revision=VERSION)).compile()
    session = onnxruntime.InferenceSession(hf_hub_download(REPOSITORY, "onnx/model.onnx", revision=VERSION))
    return tokenizer, session


def embed(text):
    """One text -> 384 numbers: the average of its word pieces, with length 1."""
    tokenizer, session = load_embedding_model()
    pieces = tokenizer.encode("query: " + text).ids[:MAX_PIECES]   # "query: " is asked by this model
    ids = np.array([pieces], dtype=np.int64)
    fields = {"input_ids": ids, "attention_mask": np.ones_like(ids), "token_type_ids": np.zeros_like(ids)}
    wanted = {field.name for field in session.get_inputs()}
    vectors = session.run(None, {name: value for name, value in fields.items() if name in wanted})[0][0]
    average = vectors.mean(axis=0)
    return average / np.linalg.norm(average)


def embed_all(texts):
    return np.array([embed(text) for text in texts])


def build_model():
    # balanced: the small classes count as much as the big one
    classifier = LogisticRegression(class_weight="balanced", alpha=0.01, max_iter=2000, random_state=SEED)
    return make_pipeline(FunctionTransformer(embed_all), classifier)
