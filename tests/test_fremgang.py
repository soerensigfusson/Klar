"""AK 25–27: Fremgang."""
import pytest

from conftest import spil_ids

SPIL = spil_ids()


def dage(*items):
    return {d: {"done": ["hoved"], "secs": s} for d, s in items}


@pytest.mark.parametrize("historik,forventet,tekst", [
    ([], 0, "dage i træk"),
    ([("2026-12-16", 60)], 1, "dag i træk"),
    ([("2026-12-16", 60), ("2026-12-15", 60), ("2026-12-14", 60)], 3, "dage i træk"),
    ([("2026-12-15", 60), ("2026-12-14", 60)], 2, "dage i træk"),        # intet i dag: fra i går
    ([("2026-12-16", 60), ("2026-12-14", 60)], 1, "dag i træk"),         # hul i går
    ([("2026-12-14", 60)], 0, "dage i træk"),                            # hverken i dag eller i går
])
def test_ak25_dage_i_traek(app, historik, forventet, tekst):
    app.aaben(lager=app.profil(days=dage(*historik)), hash="fremgang")
    assert app.page.inner_text("#streak") == str(forventet)
    assert app.page.inner_text("#streakTxt") == tekst


def test_ak26_uge_og_minutter(app):
    # Onsdag 16.12.2026; ugen er man 14. – søn 20.
    app.aaben(lager=app.profil(days=dage(("2026-12-14", 120), ("2026-12-16", 200), ("2026-12-10", 999))),
              hash="fremgang")
    pg = app.page
    dage_ = pg.locator("#uge > div")
    assert [d.inner_text() for d in dage_.all()] == list("MTOTFLS")
    klasser = [d.get_attribute("class") or "" for d in dage_.all()]
    assert ["done" in k for k in klasser] == [True, False, True, False, False, False, False]
    assert ["today" in k for k in klasser] == [False, False, True, False, False, False, False]
    assert pg.inner_text("#ugeMin") == "5 min"


def test_ak27_niveau_op_og_ned(app):
    app.aaben(lager=app.profil(levels={"moenster": 1, "anagram": 7, "hoved": 5}), hash="fremgang")
    pg = app.page
    raekker = pg.locator("#niveauer .lv")
    assert raekker.count() == len(SPIL)
    assert "Niveau 1 af 10" in raekker.nth(0).inner_text()
    assert pg.get_by_label("Mønster: lavere niveau").is_disabled()
    assert pg.get_by_label("Anagram: højere niveau").is_disabled()
    pg.get_by_label("Hovedregning: højere niveau").click()
    assert app.lager()["levels"]["hoved"] == 6
    assert "Niveau 6 af 10" in raekker.nth(SPIL.index("hoved")).inner_text()
    pg.get_by_label("Hovedregning: lavere niveau").click()
    pg.get_by_label("Hovedregning: lavere niveau").click()
    assert app.lager()["levels"]["hoved"] == 4
    bredde = raekker.nth(SPIL.index("hoved")).locator(".track > div").evaluate("e => e.style.width")
    assert bredde == "40%"
