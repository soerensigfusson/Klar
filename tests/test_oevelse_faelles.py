"""AK 10–16: fælles regler for alle øvelser."""
import math
import re

import pytest

from conftest import spil_ids

SPIL = spil_ids()


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak10_antal_runder(app, who):
    app.aaben(lager=app.profil(who=who))
    games = app.t("GAMES")
    for spil in SPIL:
        r = games[spil]["runder"]
        n = r if who == "voksen" else max(2, math.ceil(r * 0.6))
        if spil == "gitter" and app.lager()["levels"][spil] >= 9:
            n = 1
        app.start_oevelse(spil)
        assert app.page.inner_text("#taeller") == f"1 af {n}", spil
        app.page.click("#luk")


def test_ak11_visning_og_lukning_gemmer_intet(app):
    app.aaben(lager=app.profil(levels={"hoved": 3}))
    pg = app.page
    app.start_oevelse("hoved")
    assert pg.text_content("#spilLbl").lower() == "tal · hovedregning · niveau 3"
    assert pg.locator("#frem").count() == 1 and pg.locator("#luk").get_attribute("aria-label") == "Luk øvelse"
    før = app.lager()
    app.svar_runde("hoved", True)
    pg.click("#luk")
    assert app.vent("hjem")
    assert app.lager() == før


def test_ak12_rigtigt_og_forkert_svar(app):
    app.aaben(lager=app.profil())
    pg = app.page
    app.start_oevelse("talraekke")
    svar = app.t("svar()")
    knapper = pg.locator(".opts button")
    for i, txt in enumerate(knapper.all_inner_texts()):
        if int(txt.replace("−", "-")) != svar:
            knapper.nth(i).click()
            break
    assert f"det rigtige svar var {svar}" in pg.inner_text("#spil p").replace("−", "-")
    assert pg.locator(".opts .right").inner_text().replace("−", "-") == str(svar)
    pg.click("text=Videre")
    svar = app.t("svar()")
    for i, txt in enumerate(knapper.all_inner_texts()):
        if int(txt.replace("−", "-")) == svar:
            knapper.nth(i).click()
            break
    assert pg.inner_text("#spil p") == "Rigtigt."


@pytest.mark.parametrize("spil", ["anagram", "findord", "gitter"])
def test_ak13_vis_svar_taeller_som_forkert(app, spil):
    app.aaben(lager=app.profil())
    app.spil_igennem(spil, rigtige=0)
    assert app.page.inner_text("#resTal") == "0"


def test_ak14_resultatskaerm_og_knapper(app):
    app.aaben(lager=app.profil(levels={"hoved": 2}))
    pg = app.page
    n = app.spil_igennem("hoved")
    assert pg.inner_text("#resTal") == str(n)
    assert pg.inner_text("#resAf") == f"af {n} rigtige"
    assert pg.inner_text("#resTitel") == "Flot klaret."
    assert pg.inner_text("#resNiv") == "Niveau 2 → 4"
    assert re.fullmatch(r"Tid brugt \d+:\d\d", pg.inner_text("#resTid"))
    assert pg.inner_text("#resNaeste") == "Én gang til"
    pg.click("#resNaeste")
    assert app.vent("spil") and "Hovedregning" in pg.text_content("#spilLbl")
    pg.click("#luk")
    app.spil_igennem("hoved", rigtige=3)  # 3 af 6 = 50 %
    assert pg.inner_text("#resTitel") == "Godt gået."
    assert pg.inner_text("#resNiv") == "Niveau 4 fastholdt"
    pg.click("#resHjem")
    assert app.vent("hjem")
    app.spil_igennem("hoved", rigtige=0)
    assert pg.inner_text("#resTitel") == "Godt forsøgt."
    assert pg.inner_text("#resNiv") == "Niveau 4 → 3 – lidt lettere næste gang"


def reference(old, ok, runder, maks, barn):
    r = ok / runder
    if r == 1:
        return min(maks, old + 2)
    if r >= 0.8:
        return min(maks, old + 1)
    if r <= 0.4 and not barn:
        return max(1, old - 1)
    return old


def test_ak15_niveauregel(app):
    app.aaben(lager=app.profil())
    for barn in (False, True):
        for runder in (2, 3, 4, 5, 6):
            for ok in range(runder + 1):
                for old, maks in ((1, 10), (5, 10), (9, 10), (10, 10), (4, 5)):
                    got = app.t(f"nytNiveau({old},{ok},{runder},{maks},{str(barn).lower()})")
                    assert got == reference(old, ok, runder, maks, barn), (old, ok, runder, maks, barn)


def test_ak15_barn_falder_aldrig(app):
    app.aaben(lager=app.profil(who="lille", levels={"hoved": 4}))
    app.spil_igennem("hoved", rigtige=0)
    assert app.lager()["levels"]["hoved"] == 4


def test_ak16_registrering_af_dato_og_tid(app):
    app.aaben(lager=app.profil())
    app.start_oevelse("hoved")
    app.page.clock.set_fixed_time("2026-12-16T20:31:15+01:00")  # 75 sek. senere
    while not app.synlig("resultat"):
        app.svar_runde("hoved")
    dag = app.lager()["days"]["2026-12-16"]
    assert dag["done"] == ["hoved"] and dag["secs"] == 75


@pytest.mark.parametrize("spil", SPIL)
def test_alle_oevelser_kan_spilles_fejlfrit(app, spil):
    app.aaben(lager=app.profil(levels={spil: 3}))
    n = app.spil_igennem(spil)
    assert app.page.inner_text("#resTal") == str(n)
