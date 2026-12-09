import pytest

from conftest import zglos


def test_get_bez_logowania_przekierowanie(client):
    r = client.get("/zgloszenie")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def test_post_bez_logowania_przekierowanie_i_brak_zapisu(client, query):
    r = zglos(client)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    assert query("SELECT * FROM zgloszenia") == []


def test_get_zwraca_formularz(login_klient):
    assert login_klient.get("/zgloszenie").status_code == 200


def test_poprawne_zgloszenie(login_klient, query):
    r = zglos(login_klient, device="laptop", model="Dell XPS", description="Nie włącza się")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/klient")
    wiersze = query("SELECT * FROM zgloszenia")
    assert len(wiersze) == 1
    assert wiersze[0]["model"] == "Dell XPS"
    assert wiersze[0]["opis"] == "Nie włącza się"
    assert wiersze[0]["status"] == "Przyjęte"


def test_poprawne_zgloszenie_pokazuje_komunikat(login_klient):
    r = zglos(login_klient, follow_redirects=True)
    assert "Zgłoszenie zostało przyjęte" in r.get_data(as_text=True)


@pytest.mark.parametrize(
    "kwargs, komunikat",
    [
        ({"device": "telefon"}, "Wybierz rodzaj urządzenia"),
        ({"device": ""}, "Wybierz rodzaj urządzenia"),
        ({"model": ""}, "Podaj markę i model"),
        ({"description": ""}, "Opisz usterkę"),
    ],
)
def test_bledne_dane_400_bez_zapisu(login_klient, query, kwargs, komunikat):
    r = zglos(login_klient, **kwargs)
    assert r.status_code == 400
    assert komunikat in r.get_data(as_text=True)
    assert query("SELECT * FROM zgloszenia") == []


def test_same_spacje_to_puste_pola(login_klient, query):
    r = zglos(login_klient, model="   ", description="   ")
    assert r.status_code == 400
    html = r.get_data(as_text=True)
    assert "Podaj markę i model" in html
    assert "Opisz usterkę" in html
    assert query("SELECT * FROM zgloszenia") == []


def test_blad_zachowuje_wpisane_wartosci(login_klient):
    r = zglos(login_klient, device="pc", model="Lenovo", description="")
    html = r.get_data(as_text=True)
    assert 'value="Lenovo"' in html


@pytest.mark.parametrize(
    "device, etykieta",
    [("laptop", "Laptop"), ("pc", "Komputer stacjonarny"), ("other", "Inne")],
)
def test_rodzaj_urzadzenia_zapisywany_jako_etykieta(login_klient, query, device, etykieta):
    zglos(login_klient, device=device)
    assert query("SELECT urzadzenie FROM zgloszenia")[0]["urzadzenie"] == etykieta
