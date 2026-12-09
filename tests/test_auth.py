from conftest import (
    KLIENT_EMAIL,
    KLIENT_HASLO,
    SERWIS_EMAIL,
    SERWIS_HASLO,
    login,
    register,
)


def test_get_logowania(client):
    assert client.get("/login").status_code == 200


def test_logowanie_klienta(client):
    register(client)
    r = login(client, KLIENT_EMAIL, KLIENT_HASLO)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/klient")
    with client.session_transaction() as s:
        assert s["role"] == "klient"
        assert s["imie"] == "Jan"
        assert "user_id" in s


def test_logowanie_serwisu(client):
    r = login(client, SERWIS_EMAIL, SERWIS_HASLO)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/serwis")
    with client.session_transaction() as s:
        assert s["role"] == "serwis"


def test_zle_haslo_401(client):
    register(client)
    r = login(client, KLIENT_EMAIL, "Zle12345")
    assert r.status_code == 401
    assert "Nieprawidłowy email lub hasło" in r.get_data(as_text=True)
    with client.session_transaction() as s:
        assert "user_id" not in s


def test_nieznany_email_401(client):
    r = login(client, "nikt@example.com", "Haslo1234")
    assert r.status_code == 401
    assert "Nieprawidłowy email lub hasło" in r.get_data(as_text=True)


def test_email_przy_logowaniu_jest_normalizowany(client):
    register(client)
    r = login(client, "  KLIENT@Example.com ", KLIENT_HASLO)
    assert r.status_code == 302


def test_wylogowanie_czysci_sesje(login_klient):
    r = login_klient.get("/logout")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    with login_klient.session_transaction() as s:
        assert "user_id" not in s


def test_wylogowanie_pokazuje_komunikat(login_klient):
    r = login_klient.get("/logout", follow_redirects=True)
    assert "Wylogowano" in r.get_data(as_text=True)
