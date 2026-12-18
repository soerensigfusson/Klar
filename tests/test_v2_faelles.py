"""Version 2 – fælles: AK 15, 16, 21, 22."""
import math

import pytest

from conftest import spil_ids


def forventet_start(maks, start, barn):
    f = {"let": 0, "mellem": 0.3 if barn else 0.4, "svaer": 0.5 if barn else 0.7}[start]
    return max(1, math.floor(maks * f + 0.5))


def test_ak22_manglende_niveauer_faar_startniveau(app):
    # Lager fra en ældre version: spilleren har kun niveauer for nogle øvelser.
    gammel = {"levels": {"moenster": 2, "hoved": 9}, "days": {"2026-12-15": {"done": ["hoved"], "secs": 60}},
              "profile": {"who": "voksen", "start": "svaer"}}
    app.aaben(lager=gammel)
    games = app.t("GAMES")
    lv = app.lager()["levels"]
    assert lv["moenster"] == 2 and lv["hoved"] == 9          # eksisterende niveauer røres ikke
    for spil in spil_ids():
        if spil not in gammel["levels"]:
            assert lv[spil] == forventet_start(games[spil]["max"], "svaer", False), spil
    assert app.lager()["days"] == gammel["days"]


def test_ak22_barn_faar_boerneniveau(app):
    app.aaben(lager={"levels": {}, "days": {}, "profile": {"who": "lille", "start": "mellem"}})
    games, kmax = app.t("GAMES"), app.t("KMAX")
    lv = app.lager()["levels"]
    for spil in spil_ids():
        maks = kmax.get(spil, games[spil]["max"])
        assert lv[spil] == forventet_start(maks, "mellem", True), spil


GRUPPER = [["moenster", "raekke", "rotation"], ["anagram", "findord", "ordkaede"],
           ["talraekke", "hoved", "talgaade"], ["gitter", "nonogram"]]
OMR = {s: i for i, g in enumerate(GRUPPER) for s in g}


def test_ak15_bibliotek_med_11(app):
    app.aaben(lager=app.profil())
    pg = app.page
    assert pg.locator(".lib button").count() == 11
    grupper = pg.evaluate("[...document.querySelectorAll('.lib')].map(l=>[...l.querySelectorAll('button')].map(b=>b.dataset.game))")
    assert grupper == GRUPPER
    for b in pg.locator(".lib button").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44


def test_ak15_dagens_forslag_over_30_dage(app):
    app.aaben(lager=app.profil())
    navne = {g["navn"]: i for i, g in app.t("GAMES").items()}
    brugt = set()
    for d in range(30):
        dato = f"2027-01-{d + 1:02d}T12:00:00+01:00"
        app.page.clock.set_fixed_time(dato)
        app.page.reload()
        ids = [navne[r.split("\n")[1].strip()] for r in app.page.locator("#dagens .drow").all_inner_texts()]
        assert len({OMR[i] for i in ids}) == 3, (dato, ids)
        brugt |= set(ids)
    assert brugt == {s for g in GRUPPER for s in g}


NYE_SKAERME = [  # (øvelse, niveau, spillertype, selektor for trykflader, mindste størrelse)
    ("hoved", 5, "voksen", ".numpad button", 44),
    ("gitter", 10, "voksen", ".pad button", 44),
    ("gitter", 10, "voksen", ".sc", 30),
    ("rotation", 3, "voksen", ".rot-valg button", 44),
    ("rotation", 2, "lille", ".rot-valg button", 44),
    ("ordkaede", 4, "voksen", ".kd-tast button, .kd-b", 44),
    ("ordkaede", 2, "lille", ".kd-tast button, .kd-b", 44),
    ("talgaade", 6, "voksen", ".tg-b, .tg-ops button", 44),
    ("talgaade", 2, "lille", ".tg-b, .tg-ops button", 44),
    ("nonogram", 8, "voksen", ".ng-c", 30),
    ("nonogram", 4, "voksen", ".ng-c", 30),
    ("nonogram", 6, "lille", ".ng-c", 44),
]


@pytest.mark.parametrize("spil,L,who,sel,mindst", NYE_SKAERME)
def test_ak21_trykflader_paa_360(app, spil, L, who, sel, mindst):
    app.page.set_viewport_size({"width": 360, "height": 740})
    app.aaben(lager=app.profil(who=who, levels={spil: L}))
    app.start_oevelse(spil)
    app.page.wait_for_selector(sel.split(",")[0], timeout=5000)
    for b in app.page.locator(sel).all():
        box = b.bounding_box()
        assert box["width"] >= mindst and box["height"] >= mindst, (sel, box)
    for b in app.page.locator("#spilFod button, #luk").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44
    assert app.page.evaluate("document.documentElement.scrollWidth") <= 360


@pytest.mark.parametrize("who", ["stor", "lille"])
def test_ak21_intet_ur_for_boern(app, who):
    app.aaben(lager=app.profil(who=who), ur=True)
    for spil in spil_ids():
        app.start_oevelse(spil)
        assert app.page.locator(".urbar").count() == 0, spil
        app.page.clock.run_for(30000)
        assert app.page.locator("text=Tiden er gået").count() == 0, spil
        app.page.click("#luk")
        assert app.vent("hjem")


@pytest.mark.parametrize("spil,sel", [("rotation", ".rot-valg button"), ("ordkaede", ".kd-b"),
                                      ("talgaade", ".tg-b"), ("nonogram", ".ng-c"), ("hoved", ".numpad button")])
def test_ak21_moerkt_tema(app, spil, sel):
    app.page.emulate_media(color_scheme="dark")
    app.aaben(lager=app.profil(levels={spil: 1}))
    app.start_oevelse(spil)
    app.page.wait_for_selector(sel)
    bg = app.page.locator(sel).first.evaluate("e => getComputedStyle(e).backgroundColor")
    assert bg == "rgb(32, 38, 45)", bg          # --card i mørkt tema
    farve = app.page.locator(sel).first.evaluate("e => getComputedStyle(e).color")
    assert farve != "rgb(0, 0, 0)"


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak16_alle_11_kan_spilles(app, who):
    app.aaben(lager=app.profil(who=who))
    for spil in spil_ids():
        n = app.spil_igennem(spil, rigtige=1)
        assert app.page.inner_text("#resTal") == "1", spil
        assert app.page.inner_text("#resAf") == f"af {n} rigtige"
        app.page.click("#resHjem")
        if app.vent("dag", timeout=1000):          # succes-spec AK 9: dagens træning er klaret
            app.page.click("#dagHjem")
        assert app.vent("hjem")
    dag = app.lager()["days"]["2026-12-16"]
    assert sorted(dag["done"]) == sorted(spil_ids())
