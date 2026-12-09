from conftest import nowy_klient, zglos


def test_bez_logowania_przekierowanie(client):
    r = client.get("/klient")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def test_klient_widzi_tylko_swoje_zgloszenia(app, login_klient):
    zglos(login_klient, model="Moj Laptop")
    inny = nowy_klient(app)
    zglos(inny, model="Cudzy Laptop")

    html = login_klient.get("/klient").get_data(as_text=True)
    assert "Moj Laptop" in html
    assert "Cudzy Laptop" not in html


def test_zgloszenia_od_najnowszego(login_klient):
    zglos(login_klient, model="Pierwszy")
    zglos(login_klient, model="Drugi")

    html = login_klient.get("/klient").get_data(as_text=True)
    assert html.index("Drugi") < html.index("Pierwszy")


def test_pusty_stan(login_klient):
    html = login_klient.get("/klient").get_data(as_text=True)
    assert "Nie masz jeszcze żadnych urządzeń" in html
