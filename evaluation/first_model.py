"""The first model of the project (TF-IDF), kept only to compare it with the embedding model."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from app.model import SEED
from app.text import normalise

FIRST_LIMIT = 0.45      # chosen in the same way, on the training part


def build_first_model():
    letters = TfidfVectorizer(preprocessor=normalise, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
    return make_pipeline(letters, LogisticRegression(class_weight="balanced", alpha=0.1, max_iter=1000, random_state=SEED))
