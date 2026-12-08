import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
os.makedirs(app.instance_path, exist_ok=True)
app.config["DATABASE"] = os.path.join(app.instance_path, "technolab.db")
db.init_app(app)

with app.app_context():
    db.init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        haslo = request.form.get("haslo", "")
        user = db.get_db().execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], haslo):
            flash("Nieprawidłowy email lub hasło.", "error")
            return render_template("logowanie.html"), 401

        session.clear()
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session["imie"] = user["imie"]
        return redirect(url_for("serwis" if user["role"] == "serwis" else "klient"))
    return render_template("logowanie.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Wylogowano.", "success")
    return redirect(url_for("login"))


def validate_password(haslo):
    """Zwraca listę błędów hasła (pusta lista = hasło poprawne)."""
    errors = []
    if len(haslo) < 8:
        errors.append("Hasło musi mieć co najmniej 8 znaków.")
    if not any(c.isdigit() for c in haslo):
        errors.append("Hasło musi zawierać cyfrę.")
    if not any(c.isupper() for c in haslo):
        errors.append("Hasło musi zawierać wielką literę.")
    return errors


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        imie = request.form.get("imie", "").strip()
        email = request.form.get("email", "").strip().lower()
        haslo = request.form.get("haslo", "")

        errors = []
        if not imie:
            errors.append("Podaj imię.")
        if not email:
            errors.append("Podaj email.")
        errors += validate_password(haslo)

        if not errors:
            try:
                database = db.get_db()
                database.execute(
                    "INSERT INTO users (imie, email, password_hash) VALUES (?, ?, ?)",
                    (imie, email, generate_password_hash(haslo)),
                )
                database.commit()
            except sqlite3.IntegrityError:
                errors.append("Konto z tym adresem email już istnieje.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("rejestracja.html", imie=imie, email=email)

        flash("Konto zostało utworzone. Możesz się zalogować.", "success")
        return redirect(url_for("login"))
    return render_template("rejestracja.html")


def moje_zgloszenia():
    """Zgłoszenia zalogowanego klienta (najnowsze na górze)."""
    return db.get_db().execute(
        """
        SELECT id, urzadzenie, model, opis, status, created_at
        FROM zgloszenia
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (session["user_id"],),
    ).fetchall()


@app.route("/klient")
def klient():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("klient.html", zgloszenia=moje_zgloszenia())


DEVICE_TYPES = {
    "laptop": "Laptop",
    "pc": "Komputer stacjonarny",
    "other": "Inne",
}


@app.route("/zgloszenie", methods=["GET", "POST"])
def zgloszenie():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        device = request.form.get("device", "")
        model = request.form.get("model", "").strip()
        opis = request.form.get("description", "").strip()

        errors = []
        if device not in DEVICE_TYPES:
            errors.append("Wybierz rodzaj urządzenia.")
        if not model:
            errors.append("Podaj markę i model.")
        if not opis:
            errors.append("Opisz usterkę.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template(
                "zgloszenie.html",
                device=device,
                model=model,
                description=opis,
                zgloszenia=moje_zgloszenia(),
            ), 400

        database = db.get_db()
        database.execute(
            "INSERT INTO zgloszenia (user_id, urzadzenie, model, opis) VALUES (?, ?, ?, ?)",
            (session["user_id"], DEVICE_TYPES[device], model, opis),
        )
        database.commit()
        flash("Zgłoszenie zostało przyjęte.", "success")
        return redirect(url_for("klient"))
    return render_template("zgloszenie.html", zgloszenia=moje_zgloszenia())


STATUSES = ["Przyjęte", "Diagnostyka", "W naprawie", "Gotowe"]


@app.route("/serwis")
def serwis():
    if session.get("role") != "serwis":
        return redirect(url_for("login"))
    zgloszenia = db.get_db().execute(
        """
        SELECT z.id, z.urzadzenie, z.model, z.opis, z.status,
               u.imie, u.email
        FROM zgloszenia z
        JOIN users u ON u.id = z.user_id
        ORDER BY z.id DESC
        """
    ).fetchall()
    return render_template("serwis.html", zgloszenia=zgloszenia, statuses=STATUSES)


@app.route("/serwis/<int:zgloszenie_id>/status", methods=["POST"])
def zmien_status(zgloszenie_id):
    if session.get("role") != "serwis":
        return redirect(url_for("login"))
    status = request.form.get("status", "")
    if status not in STATUSES:
        flash("Nieprawidłowy status.", "error")
        return redirect(url_for("serwis"))
    database = db.get_db()
    database.execute(
        "UPDATE zgloszenia SET status = ? WHERE id = ?", (status, zgloszenie_id)
    )
    database.commit()
    flash(f"Status zgłoszenia #{zgloszenie_id} zmieniono na: {status}.", "success")
    return redirect(url_for("serwis"))


if __name__ == "__main__":
    app.run(port=8080, debug=True)