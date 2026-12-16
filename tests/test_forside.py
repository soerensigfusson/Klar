"""AK 5–9: forsiden."""
import pytest

OMR = {"moenster": "Hukommelse", "raekke": "Hukommelse", "anagram": "Ord", "findord": "Ord",
       "talraekke": "Tal", "hoved": "Tal", "gitter": "Logik"}


def dagens_ids(app):
    navne = {g["navn"]: i for i, g in app.t("GAMES").items()}
    return [navne[r.split("\n")[1].strip()] for r in app.page.locator("#dagens .drow").all_inner_texts()]


@pytest.mark.parametrize("tid,hilsen", [
    ("2026-12-16T03:00:00+01:00", "God nat."),
    ("2026-12-16T08:00:00+01:00", "Godmorgen."),
    ("2026-12-16T11:00:00+01:00", "God formiddag."),
    ("2026-12-16T14:00:00+01:00", "God eftermiddag."),
    ("2026-12-16T20:30:00+01:00", "God aften."),
])
def test_ak5_dato_og_hilsen(app, tid, hilsen):
    app.aaben(lager=app.profil(), tid=tid)
    assert app.page.inner_text("#hilsen") == hilsen
    dato = app.page.text_content("#dato").lower()
    assert "onsdag" in dato and "16. december" in dato


def test_ak6_tre_omraader_og_stabilt_samme_dag(app):
    app.aaben(lager=app.profil())
    ids = dagens_ids(app)
    assert len(ids) == 3 and len({OMR[i] for i in ids}) == 3
    app.page.reload()
    assert dagens_ids(app) == ids


def test_ak6_skifter_fra_dag_til_dag(app):
    app.aaben(lager=app.profil())
    set_ = []
    for dag in range(14, 21):
        app.page.clock.set_fixed_time(f"2026-12-{dag}T12:00:00+01:00")
        app.page.reload()
        ids = dagens_ids(app)
        assert len({OMR[i] for i in ids}) == 3
        set_.append(tuple(ids))
    assert all(set_[i] != set_[i + 1] for i in range(len(set_) - 1))


def test_ak7_8_markering_knaptekst_og_raekkefoelge(app):
    app.aaben(lager=app.profil())
    ids = dagens_ids(app)
    navn = {i: g["navn"] for i, g in app.t("GAMES").items()}
    assert app.page.inner_text("#startDag") == "Start dagens forslag"

    dag = {"2026-12-16": {"done": [ids[0]], "secs": 30}}
    app.page.evaluate("d => localStorage.setItem('klar.v1', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('klar.v1')), {days: d})))", dag)
    app.page.reload()
    rows = app.page.locator("#dagens .drow i").all_inner_texts()
    assert rows == ["✓", "2", "3"]
    assert app.page.inner_text("#startDag") == "Fortsæt dagens forslag"
    app.page.click("#startDag")
    assert navn[ids[1]] in app.page.text_content("#spilLbl")
    # Efter første ikke-gennemførte føres videre til den næste
    while not app.synlig("resultat"):
        app.svar_runde(ids[1])
    assert app.page.inner_text("#resNaeste") == "Næste: " + navn[ids[2]]

    dag = {"2026-12-16": {"done": ids, "secs": 30}}
    app.page.evaluate("d => localStorage.setItem('klar.v1', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('klar.v1')), {days: d})))", dag)
    app.page.goto(app.base_url + "/index.html?test")
    assert app.page.inner_text("#startDag") == "Klaret i dag – tag en ekstra runde"


def test_ak9_bibliotek(app):
    app.aaben(lager=app.profil())
    pg = app.page
    assert pg.locator(".lib button").count() == 7
    assert pg.evaluate("[...document.querySelectorAll('#v-hjem .lib')].map(l=>l.previousElementSibling.textContent)") == [
        "Hukommelse", "Ord", "Tal", "Logik"]
    grupper = pg.evaluate("[...document.querySelectorAll('.lib')].map(l=>[...l.querySelectorAll('button')].map(b=>b.dataset.game))")
    assert grupper == [["moenster", "raekke"], ["anagram", "findord"], ["talraekke", "hoved"], ["gitter"]]
    games = app.t("GAMES")
    for spil in games:
        pg.click(f".lib button[data-game={spil}]")
        assert app.vent("spil") and games[spil]["navn"] in pg.text_content("#spilLbl")
        pg.click("#luk")
