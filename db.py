import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    """Połączenie z bazą — jedno na żądanie."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Tworzy tabele ze schema.sql (bezpieczne przy ponownym uruchomieniu)."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    # migracja: dodanie kolumny model do istniejącej bazy
    columns = [r["name"] for r in db.execute("PRAGMA table_info(zgloszenia)")]
    if "model" not in columns:
        db.execute("ALTER TABLE zgloszenia ADD COLUMN model TEXT NOT NULL DEFAULT ''")
    # konto serwisowe (tymczasowe dane — zmień hasło)
    db.execute(
        "INSERT OR IGNORE INTO users (imie, email, password_hash, role) VALUES (?, ?, ?, 'serwis')",
        ("Serwis", "serwis@gmail.com", generate_password_hash("1234")),
    )
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("Baza danych zainicjalizowana.")