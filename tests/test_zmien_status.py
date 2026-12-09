import pytest

from conftest import nowy_klient, zglos


@pytest.fixture
def zgloszenie_id(app):
    """Tworzy jedno zgłoszenie (id=1) od osobnego klienta."""
    zglos(nowy_klient(app))
    return 1


def status_w_bazie(query, zid=1):
    return query("SELECT status FROM zgloszenia WHERE id = ?", (zid,))[0]["status"]


def test_bez_logowania_przekierowanie_i_brak_zmiany(client, query, zgloszenie_id):
    r = client.post(f"/serwis/{zgloszenie_id}/status", data={"status": "Gotowe"})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    assert status_w_bazie(query) == "Przyjęte"


def test_klient_nie_moze_zmienic_statusu(login_klient, query, zgloszenie_id):
    r = login_klient.post(f"/serwis/{zgloszenie_id}/status", data={"status": "Gotowe"})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    assert status_w_bazie(query) == "Przyjęte"


@pytest.mark.parametrize("status", ["Przyjęte", "Diagnostyka", "W naprawie", "Gotowe"])
def test_zmiana_na_kazdy_status(login_serwis, query, zgloszenie_id, status):
    r = login_serwis.post(
        f"/serwis/{zgloszenie_id}/status", data={"status": status}, follow_redirects=True
    )
    assert f"zmieniono na: {status}" in r.get_data(as_text=True)
    assert status_w_bazie(query) == status


def test_nieprawidlowy_status(login_serwis, query, zgloszenie_id):
    r = login_serwis.post(
        f"/serwis/{zgloszenie_id}/status", data={"status": "Wymyślony"}, follow_redirects=True
    )
    assert "Nieprawidłowy status" in r.get_data(as_text=True)
    assert status_w_bazie(query) == "Przyjęte"


def test_nieistniejace_zgloszenie(login_serwis, query, zgloszenie_id):
    r = login_serwis.post("/serwis/999/status", data={"status": "Gotowe"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "Zgłoszenie #999 nie istnieje" in html
    assert "zmieniono" not in html
    assert status_w_bazie(query) == "Przyjęte"
