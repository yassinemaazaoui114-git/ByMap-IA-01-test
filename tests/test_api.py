import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import main
from app.cascade import Moderator


@pytest.fixture
def client():
    # The 10 practice texts are enough to test the path of a request, not the quality of the model
    texts = pd.read_csv("data/tricky_texts.csv")
    main.app.state.moderator = Moderator(texts["text"], texts["label"])
    return TestClient(main.app)  # without "with": the real start-up training is skipped


def ask(client, text):
    return client.post("/moderate/text", json={"text": text})


def test_rule_decides(client):
    reply = ask(client, "Votre colis est bloqué. Payez 3 DT ici : https://example.com/colis").json()
    assert reply["label"] == "scam"
    assert reply["decided_by"] == "rules"
    assert reply["needs_review"] is False


def test_model_decides_when_it_is_sure(client):
    main.app.state.moderator.limit = 0
    reply = ask(client, "Vends vélo enfant, 80 DT").json()
    assert reply["decided_by"] == "model"
    assert reply["needs_review"] is False


def test_human_decides_when_the_model_is_not_sure(client):
    main.app.state.moderator.limit = 1.01
    reply = ask(client, "Vends vélo enfant, 80 DT").json()
    assert reply["decided_by"] == "human_review"
    assert reply["needs_review"] is True


def test_suspicious_link_goes_to_a_human(client):
    main.app.state.moderator.limit = 0
    assert ask(client, "Regarde ça https://bit.ly/abc").json()["needs_review"] is True


@pytest.mark.parametrize("text", ["", "   ", "a" * 2001])
def test_bad_text_is_refused(client, text):
    assert ask(client, text).status_code == 422
