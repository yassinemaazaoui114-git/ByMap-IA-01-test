"""The cascade: rules, then the model, then a human when the model is not sure."""
from app.model import build_model
from app.rules import check_rules, has_suspicious_link

RULE_SCORE = 0.95         # chosen by hand: a rule gives no probability
CONFIDENCE_LIMIT = 0.7   # under this, a human decides. Chosen with evaluation/choose_limit.py


class Moderator:
    def __init__(self, texts, labels, limit=CONFIDENCE_LIMIT, model=None):
        self.model = (model or build_model()).fit(texts, labels)
        self.limit = limit

    def moderate(self, text):
        rule = check_rules(text)
        if rule:
            label, reason = rule
            return answer(label, RULE_SCORE, "rules", reason, False)

        chances = self.model.predict_proba([text])[0]
        best = chances.argmax()
        label, score = str(self.model.classes_[best]), float(chances[best])

        if has_suspicious_link(text):
            return answer(label, score, "human_review", "the link hides where it goes", True)
        if score < self.limit:
            return answer(label, score, "human_review", f"the model is not sure (best guess: {label})", True)
        return answer(label, score, "model", f"the text looks like the {label} examples", False)


def answer(label, score, decided_by, reason, needs_review):
    return {"label": label, "score": round(score, 3), "decided_by": decided_by, "reason": reason,
            "needs_review": needs_review}
