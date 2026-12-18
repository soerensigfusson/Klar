"""AK 28–33: lagring, installation, offline, opdatering og tema."""
import functools
import http.server
import json
import pathlib
import shutil
import socketserver
import threading

import pytest

from conftest import ROD, SEED_SCRIPT, _StilleHandler, spil_ids

FILER = ["index.html", "sw.js", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"]


def test_ak28_fremgang_overlever_genindlaesning(app):
    app.aaben(lager=app.profil())
    app.spil_igennem("hoved")
    for_ = app.lager()
    app.page.reload()
    assert app.lager() == for_
    app.page.goto(app.base_url + "/index.html?test#fremgang")
    assert app.page.inner_text("#streak") == "1"


def test_ak29_gammelt_format_indlaeses(app):
    gammel = {"levels": {"moenster": 6, "hoved": 3}, "days": {"2026-12-15": {"done": ["hoved"], "secs": 90}}}
    app.aaben(lager=gammel)
    assert app.vent("start")
    app.page.click("#startOk")
    lager = app.lager()
    assert lager["days"] == gammel["days"]
    assert lager["levels"]["moenster"] == 6
    app.page.goto(app.base_url + "/index.html?test#fremgang")
    assert app.page.inner_text("#streak") == "1"


def test_ak29_oedelagt_lager_giver_ingen_fejl(app):
    app.page.add_init_script("localStorage.setItem('klar.v1','{ikke json')")
    app.aaben(lager=None)
    assert app.vent("start")


def test_ak30_manifest_og_ikoner(app):
    app.aaben(lager=app.profil())
    pg = app.page
    assert pg.get_attribute("link[rel=manifest]", "href") == "manifest.webmanifest"
    assert pg.get_attribute("link[rel=apple-touch-icon]", "href") == "icon-180.png"
    assert pg.get_attribute("meta[name=apple-mobile-web-app-title]", "content") == "Klar"
    m = json.loads((ROD / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert m["short_name"] == "Klar" and m["display"] == "standalone"
    assert m["start_url"] == "." and m["lang"] == "da"
    stoerrelser = {i["sizes"] for i in m["icons"]}
    assert {"192x192", "512x512"} <= stoerrelser
    for ikon in ["icon-180.png"] + [i["src"] for i in m["icons"]]:
        assert pg.request.get(app.base_url + "/" + ikon).status == 200


# ---------- offline og opdatering kræver service worker og egen server ----------
@pytest.fixture
def kopi(tmp_path):
    for f in FILER:
        shutil.copy(ROD / f, tmp_path / f)
    handler = functools.partial(_StilleHandler, directory=str(tmp_path))
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler) as srv:
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        yield tmp_path, f"http://127.0.0.1:{srv.server_address[1]}"
        srv.shutdown()


@pytest.fixture
def sw_side(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="da-DK",
                              timezone_id="Europe/Copenhagen")
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    ctx.add_init_script(SEED_SCRIPT % 1)
    ctx.add_init_script("if(!localStorage.getItem('klar.v1'))localStorage.setItem('klar.v1',"
                        + json.dumps(json.dumps({"levels": {}, "days": {}, "profile": {"who": "voksen", "start": "let"}}))
                        + ")")
    pg = ctx.new_page()
    fejl = []
    pg.on("pageerror", lambda e: fejl.append(str(e)))
    yield ctx, pg, fejl
    ctx.close()
    assert fejl == []


def vent_paa_sw(pg):
    pg.evaluate("navigator.serviceWorker.ready.then(()=>true)")
    pg.wait_for_function("navigator.serviceWorker.controller !== null", timeout=10000) if \
        pg.evaluate("navigator.serviceWorker.controller") else pg.reload()
    pg.wait_for_function("navigator.serviceWorker.controller !== null", timeout=10000)


def test_ak31_virker_offline(kopi, sw_side):
    mappe, url = kopi
    ctx, pg, _ = sw_side
    pg.goto(url + "/index.html")
    vent_paa_sw(pg)
    ctx.set_offline(True)
    pg.goto(url + "/")
    assert pg.locator("#v-hjem:not([hidden])").count() == 1
    for spil in spil_ids():
        pg.click(f".lib button[data-game={spil}]")
        assert pg.locator("#v-spil:not([hidden])").count() == 1
        pg.click("#luk")
        pg.wait_for_selector("#v-hjem:not([hidden])")
    for f in ["manifest.webmanifest", "icon-192.png"]:
        assert pg.evaluate("f => fetch(f).then(r => r.ok)", f)


def test_ak32_ny_version_senest_ved_naeste_aabning(kopi, sw_side):
    mappe, url = kopi
    ctx, pg, _ = sw_side
    pg.goto(url + "/index.html")
    vent_paa_sw(pg)
    # Udgiv en ny version
    html = (mappe / "index.html").read_text(encoding="utf-8").replace("Godmorgen", "Godmorgen!", 1)
    html = html.replace("<title>Klar – brain trainer</title>", "<title>Klar – ny version</title>")
    (mappe / "index.html").write_text(html, encoding="utf-8")
    sw = (mappe / "sw.js").read_text(encoding="utf-8")
    import re
    sw = re.sub(r"klar-v(\d+)", lambda m: "klar-v%d" % (int(m.group(1)) + 1), sw, count=1)
    (mappe / "sw.js").write_text(sw, encoding="utf-8")
    pg.goto(url + "/index.html")       # åbning med net: henter den nye version i baggrunden
    pg.wait_for_timeout(1500)
    pg.goto(url + "/index.html")       # næste åbning
    assert pg.title() == "Klar – ny version"


@pytest.mark.parametrize("tema,farve", [("light", "rgb(243, 241, 236)"), ("dark", "rgb(23, 27, 32)")])
def test_ak33_tema(app, tema, farve):
    app.page.emulate_media(color_scheme=tema)
    app.aaben(lager=app.profil())
    assert app.page.evaluate("getComputedStyle(document.body).backgroundColor") == farve


def test_ordbog_virker_offline(kopi, sw_side):
    """Ordbog AK 10: ordbogen er en del af appen og virker uden net."""
    mappe, url = kopi
    ctx, pg, _ = sw_side
    pg.goto(url + "/index.html")
    vent_paa_sw(pg)
    ctx.set_offline(True)
    pg.goto(url + "/index.html?test")
    assert pg.evaluate("window.__klarTest.erOrdbogsord('GIK') && window.__klarTest.erOrdbogsord('HUSE')")
    assert pg.evaluate("window.__klarTest.gyldigtSkridt('FIK','GIK','voksen')")


def test_succes_virker_offline(kopi, sw_side):
    """Succes AK 16: overlay, resultatskærm og lyd virker uden net."""
    mappe, url = kopi
    ctx, pg, _ = sw_side
    pg.goto(url + "/index.html")
    vent_paa_sw(pg)
    ctx.set_offline(True)
    pg.goto(url + "/index.html?test")
    pg.click(".lib button[data-game=talraekke]")
    svar = pg.evaluate("window.__klarTest.svar()")
    knapper = pg.locator(".opts button")
    for i, t in enumerate(knapper.all_inner_texts()):
        if int(t.replace("−", "-")) == svar:
            knapper.nth(i).click()
            break
    assert pg.evaluate("document.getElementById('ok').classList.contains('vis')")
