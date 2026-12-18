"""Dobbelttryk – AK 1–5 (specs/dobbelttryk/spec.md)."""
import pytest

from conftest import App


@pytest.fixture
def mobil(browser, base_url):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
                              device_scale_factor=3, locale="da-DK", timezone_id="Europe/Copenhagen",
                              service_workers="block")
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    a = App(ctx.new_page(), base_url)
    yield a
    ctx.close()
    assert a.fejl == []


def dobbelttryk(pg, loc):
    box = loc.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.touchscreen.tap(x, y)
    pg.wait_for_timeout(60)
    pg.touchscreen.tap(x, y)
    pg.wait_for_timeout(400)


def touch_action(pg, sel):
    return pg.locator(sel).first.evaluate("e => getComputedStyle(e).touchAction")


SKAERME = [  # (øvelse, niveau, selektorer der skal kunne dobbelttrykkes)
    ("nonogram", 1, [".ng-c", ".ng-rk"]),
    ("gitter", 9, [".sc", ".pad button"]),
    ("hoved", 3, [".numpad button", ".expr"]),
    ("ordkaede", 3, [".kd-b", ".kd-tast button"]),
    ("talgaade", 2, [".tg-b", ".tg-ops button"]),
    ("rotation", 2, [".rot-valg button"]),
    ("moenster", 1, [".cell"]),
]


def test_ak1_touch_action_overalt(mobil):
    mobil.aaben(lager=mobil.profil())
    pg = mobil.page
    for sel in ["html", "body", ".lib button", "#hilsen", "nav button"]:
        assert touch_action(pg, sel) == "manipulation", sel
    for spil, L, sels in SKAERME:
        pg.evaluate(f"(()=>{{var s=JSON.parse(localStorage.getItem('klar.v1'));s.levels['{spil}']={L};localStorage.setItem('klar.v1',JSON.stringify(s))}})()")
        pg.goto(mobil.base_url + "/index.html?test")
        mobil.start_oevelse(spil)
        for sel in sels + ["#v-spil", "#spil p"]:
            pg.wait_for_selector(sel)
            assert touch_action(pg, sel) == "manipulation", (spil, sel)
        pg.click("#luk")


def test_ak1_dobbelttryk_zoomer_ikke(mobil):
    mobil.aaben(lager=mobil.profil(levels={"nonogram": 1}))
    pg = mobil.page
    dobbelttryk(pg, pg.locator("#hilsen"))
    assert pg.evaluate("visualViewport.scale") == 1
    mobil.start_oevelse("nonogram")
    dobbelttryk(pg, pg.locator(".ng-c").first)
    assert pg.evaluate("visualViewport.scale") == 1


def test_ak2_begge_tryk_taeller(mobil):
    mobil.aaben(lager=mobil.profil(levels={"nonogram": 1, "hoved": 3}))
    pg = mobil.page
    mobil.start_oevelse("nonogram")
    felt = pg.locator(".ng-c").first
    dobbelttryk(pg, felt)
    assert "x" in felt.get_attribute("class").split()
    pg.click("#luk")
    mobil.start_oevelse("hoved")
    dobbelttryk(pg, pg.get_by_role("button", name="1", exact=True))
    assert pg.inner_text(".svarfelt") == "11"


def test_ak3_zoom_med_to_fingre_tilladt(mobil):
    mobil.aaben(lager=mobil.profil())
    meta = mobil.page.get_attribute("meta[name=viewport]", "content").replace(" ", "")
    assert "user-scalable=no" not in meta and "maximum-scale" not in meta
    assert touch_action(mobil.page, "html") in ("manipulation", "auto")   # manipulation tillader pinch-zoom


def test_ak4_ingen_tekstmarkering(mobil):
    mobil.aaben(lager=mobil.profil(levels={"hoved": 3}))
    pg = mobil.page
    for sel in [".lib button"]:
        assert pg.locator(sel).first.evaluate("e => getComputedStyle(e).userSelect") == "none"
    mobil.start_oevelse("hoved")
    for sel in ["#spil", ".numpad button", ".expr"]:
        assert pg.locator(sel).first.evaluate("e => getComputedStyle(e).userSelect") == "none", sel
    dobbelttryk(pg, pg.locator(".expr"))
    assert pg.evaluate("String(getSelection())") == ""
