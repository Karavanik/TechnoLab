import sqlite3

import pytest

import db


def test_init_db_jest_idempotentny(app, query):
    hash_przed = query("SELECT password_hash FROM users WHERE role = 'serwis'")[0][0]
    with app.app_context():
        db.init_db()
        db.init_db()
    wiersze = query("SELECT password_hash FROM users WHERE role = 'serwis'")
    assert len(wiersze) == 1
    assert wiersze[0][0] == hash_przed


def test_konto_serwisowe_istnieje(query):
    wiersze = query("SELECT email FROM users WHERE role = 'serwis'")
    assert [w["email"] for w in wiersze] == ["serwis@gmail.com"]


def test_klucze_obce_wlaczone(app):
    with app.app_context():
        assert db.get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1
        with pytest.raises(sqlite3.IntegrityError):
            db.get_db().execute(
                "INSERT INTO zgloszenia (user_id, urzadzenie, model, opis) VALUES (999, 'Laptop', 'X', 'Y')"
            )


def test_polaczenie_zamykane_po_zadaniu(app):
    with app.app_context():
        conn = db.get_db()
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")
