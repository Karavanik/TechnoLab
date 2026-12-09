import pytest

import db
from app import create_app

KLIENT_EMAIL = "klient@example.com"
KLIENT_HASLO = "Haslo1234"
SERWIS_EMAIL = "serwis@gmail.com"
SERWIS_HASLO = "1234"


@pytest.fixture
def app(tmp_path):
    """Aplikacja ze świeżą bazą w katalogu tymczasowym (osobna dla każdego testu)."""
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def query(app):
    """Wykonuje SELECT na bazie testowej i zwraca listę wierszy."""

    def run(sql, params=()):
        with app.app_context():
            return db.get_db().execute(sql, params).fetchall()

    return run


def register(client, imie="Jan", email=KLIENT_EMAIL, haslo=KLIENT_HASLO, **kwargs):
    return client.post(
        "/register", data={"imie": imie, "email": email, "haslo": haslo}, **kwargs
    )


def login(client, email, haslo, **kwargs):
    return client.post("/login", data={"email": email, "haslo": haslo}, **kwargs)


@pytest.fixture
def login_klient(client):
    """Rejestruje klienta i loguje go; zwraca klienta HTTP."""
    register(client)
    login(client, KLIENT_EMAIL, KLIENT_HASLO)
    return client


@pytest.fixture
def login_serwis(client):
    """Loguje konto serwisowe; zwraca klienta HTTP."""
    login(client, SERWIS_EMAIL, SERWIS_HASLO)
    return client

def nowy_klient(app, email="inny@example.com", imie="Anna"):
    """Osobny, zalogowany klient HTTP (do testów z kilkoma użytkownikami)."""
    c = app.test_client()
    register(c, imie=imie, email=email)
    login(c, email, KLIENT_HASLO)
    return c


def zglos(client, device="laptop", model="Dell XPS", description="Nie włącza się", **kwargs):
    return client.post(
        "/zgloszenie",
        data={"device": device, "model": model, "description": description},
        **kwargs,
    )
