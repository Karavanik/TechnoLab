from conftest import nowy_klient, zglos


def test_bez_logowania_przekierowanie(client):
    r = client.get("/serwis")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def test_klient_nie_ma_dostepu(login_klient):
    r = login_klient.get("/serwis")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def test_serwis_widzi_zgloszenia_wszystkich_z_emailem(app, login_serwis):
    zglos(nowy_klient(app, "a@example.com", "Anna"), model="Laptop Anny")
    zglos(nowy_klient(app, "b@example.com", "Bartek"), model="PC Bartka")

    html = login_serwis.get("/serwis").get_data(as_text=True)
    for tekst in ("Laptop Anny", "PC Bartka", "a@example.com", "b@example.com", "Anna", "Bartek"):
        assert tekst in html


def test_serwis_zgloszenia_od_najnowszego(app, login_serwis):
    zglos(nowy_klient(app, "a@example.com"), model="Pierwszy")
    zglos(nowy_klient(app, "b@example.com"), model="Drugi")

    html = login_serwis.get("/serwis").get_data(as_text=True)
    assert html.index("Drugi") < html.index("Pierwszy")
