"""Version 2 – AK 12–14: diskret påmindelse."""
import pytest


def dage(*datoer):
    return {d: {"done": ["hoved"], "secs": 60} for d in datoer}


@pytest.mark.parametrize("historik,tekst", [
    ([], "Du har ikke trænet i dag endnu."),
    (["2026-12-15"], "Du har ikke trænet i dag endnu."),
    (["2026-12-15", "2026-12-14"], "Træn i dag for at holde dine 2 dage i træk."),
    (["2026-12-15", "2026-12-14", "2026-12-13", "2026-12-12", "2026-12-11"], "Træn i dag for at holde dine 5 dage i træk."),
    (["2026-12-14", "2026-12-13"], "Du har ikke trænet i dag endnu."),   # hul i går: stimen er brudt
])
def test_ak12_tekst(app, historik, tekst):
    app.aaben(lager=app.profil(days=dage(*historik)))
    p = app.page.locator("#paamind")
    assert p.is_visible()
    assert p.inner_text() == tekst
    # står under hilsenen
    assert app.page.evaluate("document.getElementById('hilsen').nextElementSibling.id") == "paamind"


def test_ak13_forsvinder_naar_der_er_traenet(app):
    app.aaben(lager=app.profil(days=dage("2026-12-15", "2026-12-14")))
    assert app.page.locator("#paamind").is_visible()
    app.spil_igennem("hoved")
    app.page.click("#resHjem")
    assert app.vent("hjem")
    assert not app.page.locator("#paamind").is_visible()


def test_ak13_vises_ikke_naar_der_er_traenet_i_dag(app):
    app.aaben(lager=app.profil(days=dage("2026-12-16", "2026-12-15")))
    assert not app.page.locator("#paamind").is_visible()


def test_ak14_neutral_farve(app):
    app.aaben(lager=app.profil())
    farver = app.page.evaluate("""() => {
        const p = getComputedStyle(document.getElementById('paamind'));
        const ref = getComputedStyle(document.getElementById('dato'));
        return [p.color, ref.color, p.backgroundColor, p.fontWeight];
    }""")
    assert farver[0] == farver[1]                    # samme dæmpede farve som datoen
    assert farver[2] in ("rgba(0, 0, 0, 0)", "transparent")
    assert int(farver[3]) <= 500
