"""AK 17–18: Mønster og Rækkefølge."""
import pytest


def test_ak17_parametre(app):
    app.aaben(lager=app.profil())
    for L in range(1, 11):
        p = app.t(f"moensterParams({L}, false)")
        n = 3 if L <= 2 else 4 if L <= 5 else 5 if L <= 8 else 6
        assert (p["n"], p["k"]) == (n, L + 2)
        pb = app.t(f"moensterParams({L}, true)")
        assert pb["visMs"] == pytest.approx(p["visMs"] * 1.4)


def test_ak17_tjek_kraever_rigtigt_antal_og_viser_fejl(app):
    app.aaben(lager=app.profil(levels={"moenster": 4}))
    pg = app.page
    app.start_oevelse("moenster")
    assert pg.locator(".cell").count() == 16
    assert pg.locator(".cell.on").count() == 6
    pg.wait_for_selector("text=Tjek", timeout=20000)
    assert pg.locator(".cell.on").count() == 0
    tjek = pg.locator("button:has-text('Tjek')")
    felter = app.t("svar()")
    forkerte = [i for i in range(16) if i not in felter]
    valg = felter[:4] + forkerte[:2]
    for n, i in enumerate(valg[:-1]):
        pg.locator(".cell").nth(i).click()
        assert tjek.is_disabled()
    pg.locator(".cell").nth(valg[-1]).click()
    assert tjek.is_enabled()
    tjek.click()
    assert pg.locator(".cell.miss").count() == 2
    assert pg.locator(".cell.bad").count() == 2
    assert "manglede" in pg.inner_text("#spil p")


def test_ak18_ingen_gentagelse_lige_efter_hinanden(app):
    app.aaben(lager=app.profil())
    for L in range(1, 11):
        p = app.t(f"raekkeParams({L})")
        assert p["len"] == L + 2 and p["n"] == (3 if L <= 5 else 4)
        for _ in range(50):
            seq = app.t(f"raekkeSekvens({p['n']}, {p['len']})")
            assert len(seq) == p["len"]
            assert all(0 <= x < p["n"] ** 2 for x in seq)
            assert all(seq[i] != seq[i + 1] for i in range(len(seq) - 1))


def test_ak18_forkert_tryk_afslutter_runden(app):
    app.aaben(lager=app.profil())
    pg = app.page
    app.start_oevelse("raekke")
    pg.wait_for_selector("text=Tryk felterne", timeout=30000)
    seq = app.t("svar()")
    pg.locator(".cell").nth(seq[0]).click()
    forkert = next(i for i in range(9) if i != seq[1])
    pg.locator(".cell").nth(forkert).click()
    assert pg.locator(".cell:not([disabled])").count() == 0
    assert pg.locator(".cell.miss").count() == 1
    assert pg.locator(f".cell >> nth={seq[1]}").get_attribute("class").count("miss") == 1
    assert pg.locator("text=Videre").count() == 1
