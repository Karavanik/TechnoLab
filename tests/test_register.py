import pytest
from werkzeug.security import check_password_hash

from conftest import KLIENT_EMAIL, KLIENT_HASLO, register


def test_get_zwraca_formularz(client):
    assert client.get("/register").status_code == 200


def test_sukces_przekierowuje_do_logowania(client, query):
    r = register(client)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    assert len(query("SELECT * FROM users WHERE email = ?", (KLIENT_EMAIL,))) == 1


def test_sukces_pokazuje_komunikat(client):
    r = register(client, follow_redirects=True)
    assert "Konto zostało utworzone" in r.get_data(as_text=True)


@pytest.mark.parametrize(
    "kwargs, komunikat",
    [
        ({"imie": ""}, "Podaj imię"),
        ({"imie": "   "}, "Podaj imię"),
        ({"email": ""}, "Podaj email"),
        ({"haslo": "abc"}, "Hasło musi"),
    ],
)
def test_bledne_dane_nie_tworza_konta(client, query, kwargs, komunikat):
    r = register(client, **kwargs)
    assert r.status_code == 200
    assert komunikat in r.get_data(as_text=True)
    assert query("SELECT * FROM users WHERE role = 'klient'") == []


def test_duplikat_emaila(client, query):
    register(client)
    r = register(client, imie="Inny")
    assert "już istnieje" in r.get_data(as_text=True)
    assert len(query("SELECT * FROM users WHERE role = 'klient'")) == 1


def test_email_jest_normalizowany(client, query):
    register(client, email="  Jan@Example.COM ")
    assert query("SELECT email FROM users WHERE role = 'klient'")[0]["email"] == "jan@example.com"


def test_formularz_zachowuje_wpisane_wartosci_przy_bledzie(client):
    r = register(client, imie="Anna", email="anna@example.com", haslo="abc")
    html = r.get_data(as_text=True)
    assert 'value="Anna"' in html
    assert 'value="anna@example.com"' in html


def test_haslo_zapisane_jako_hash(client, query):
    register(client)
    h = query("SELECT password_hash FROM users WHERE email = ?", (KLIENT_EMAIL,))[0][0]
    assert h != KLIENT_HASLO
    assert check_password_hash(h, KLIENT_HASLO)


def test_domyslna_rola_to_klient(client, query):
    register(client)
    assert query("SELECT role FROM users WHERE email = ?", (KLIENT_EMAIL,))[0]["role"] == "klient"
