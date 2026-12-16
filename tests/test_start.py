"""AK 1–4: første start og spillervalg."""
import math

import pytest

SPIL = ["moenster", "raekke", "anagram", "findord", "talraekke", "hoved", "gitter"]


def forventet_start(maks, start, barn):
    f = {"let": 0, "mellem": 0.3 if barn else 0.4, "svaer": 0.5 if barn else 0.7}[start]
    return max(1, math.floor(maks * f + 0.5))


def maks_for(app, spil, who):
    games, kmax = app.t("GAMES"), app.t("KMAX")
    return kmax[spil] if who != "voksen" and spil in kmax else games[spil]["max"]


def test_ak1_startskaerm_med_standardvalg(app):
    app.aaben(lager=None)
    assert app.vent("start")
    pg = app.page
    assert pg.inner_text("#v-start h1") == "Hvem skal spille?"
    assert [b.strip().split("\n")[0] for b in pg.locator("#segWho button").all_inner_texts()] == [
        "Voksen", "Barn 10–12 år", "Barn 7–9 år"]
    assert pg.locator("#segStart button").all_inner_texts() == ["Let", "Mellem", "Svær"]
    assert pg.get_attribute("#segWho button[data-v=voksen]", "aria-pressed") == "true"
    assert pg.get_attribute("#segStart button[data-v=mellem]", "aria-pressed") == "true"


@pytest.mark.parametrize("maks", [5, 7, 8, 10])
@pytest.mark.parametrize("start", ["let", "mellem", "svaer"])
@pytest.mark.parametrize("barn", [False, True])
def test_ak2_startniveau_regel(app, maks, start, barn):
    app.aaben(lager=app.profil())
    assert app.t(f"startNiveau({maks}, '{start}', {str(barn).lower()})") == forventet_start(maks, start, barn)


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
@pytest.mark.parametrize("start", ["let", "mellem", "svaer"])
def test_ak2_niveauer_efter_kom_i_gang(app, who, start):
    app.aaben(lager=None)
    app.page.click(f"#segWho button[data-v={who}]")
    app.page.click(f"#segStart button[data-v={start}]")
    app.page.click("#startOk")
    assert app.vent("hjem")
    lager = app.lager()
    assert lager["profile"] == {"who": who, "start": start}
    for spil in SPIL:
        assert lager["levels"][spil] == forventet_start(maks_for(app, spil, who), start, who != "voksen"), spil


def test_ak3_gamle_niveauer_saenkes_ikke(app):
    gammel = {"levels": {"moenster": 9, "anagram": 2, "hoved": 6}, "days": {}}
    app.aaben(lager=gammel)
    assert app.vent("start")
    app.page.click("#segStart button[data-v=svaer]")
    app.page.click("#startOk")
    lv = app.lager()["levels"]
    assert lv["moenster"] == 9            # højere end svær-start (7): bevares
    assert lv["anagram"] == 5             # lavere end svær-start (5): hæves
    assert lv["hoved"] == 7               # 6 < 7: hæves
    for spil in SPIL:
        assert lv[spil] >= gammel["levels"].get(spil, 1)


def test_ak4_skift_spiller_viser_valg_og_nulstiller(app):
    app.aaben(lager=app.profil(who="stor", start="svaer", levels={s: 4 for s in SPIL}), hash="fremgang")
    app.page.click("#skift")
    assert app.vent("start")
    assert app.page.get_attribute("#segWho button[data-v=stor]", "aria-pressed") == "true"
    assert app.page.get_attribute("#segStart button[data-v=svaer]", "aria-pressed") == "true"
    app.page.click("#segStart button[data-v=let]")
    app.page.click("#startOk")
    assert all(v == 1 for v in app.lager()["levels"].values())
