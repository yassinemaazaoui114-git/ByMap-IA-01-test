import pytest

from app.rules import check_rules, has_suspicious_link
from app.text import normalise


@pytest.mark.parametrize("text", [
    "Votre colis est bloqué. Payez 3 DT de frais ici : https://example.com/colis",
    "Rba7t 5000 DT! Ab3ath 50 DT bech testalem el jeyza",
    "ربحت 5000 دينار! ابعث 50 دينار باش تستلم الجايزة",
    "Envoyez-moi le code reçu par SMS pour confirmer",
    "Faites un mandat : envoyez le mandat au 00 123 456",
])
def test_clear_scams(text):
    assert check_rules(text)[0] == "scam"


@pytest.mark.parametrize("text", [
    "Sabbat jdid, 45 DT, 00 123 456",
    "صباط جديد 45 دينار 00 123 456",
    "Vends vélo enfant bon état, 80 DT, à débattre",
    "Code promo NOUR10 : -10% sur les robes",
    "Suivez notre page, partagez : pizza 9 DT ce soir",
    "Livraison 7 DT, vous payez à la réception",
    "Vous payez 20 DT sur place, sans frais",
    "Poisson frais, 18 DT le kilo, vous payez au marché",
    "Quelqu'un a reçu le code de la porte du parking ?",
    "Le vendeur m'a rendu 5 DT pris par erreur, merci",
    "J'ai un problème avec la page du restaurant, elle ne marche plus",
])
def test_honest_posts_are_not_stopped(text):
    assert check_rules(text) is None


def test_asking_for_followers_is_spam():
    assert check_rules("Aimez la page, partagez et taguez 3 amis")[0] == "spam"


def test_short_link_is_suspicious():
    assert has_suspicious_link("regarde https://bit.ly/abc")
    assert not has_suspicious_link("regarde https://example.com/abc")


def test_normalise():
    assert normalise("Barchaaaa  5000 DT") == "barcha 5000 dt"
    assert normalise("أهلاً") == "اهلا"
