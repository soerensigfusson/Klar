"""Succes – AK 1–16 (specs/succes/spec.md)."""
import pytest

from conftest import spil_ids

NIVEAU = {"gitter": 1, "nonogram": 1, "ordkaede": 1, "talgaade": 1, "moenster": 1, "raekke": 1}


def overlay_synlig(app):
    return app.page.evaluate("""() => { const o = document.getElementById('ok');
        return !!o && o.classList.contains('vis') && getComputedStyle(o).display !== 'none'; }""")


# ---------- AK 1 ----------
@pytest.mark.parametrize("spil", spil_ids())
def test_ak1_flueben_og_pop_i_alle_oevelser(app, spil):
    app.aaben(lager=app.profil(levels={spil: NIVEAU.get(spil, 2)}))
    app.page.evaluate("window.__klarTest.tempo(5000)")
    app.start_oevelse(spil)
    app.besvar(spil, True)
    assert overlay_synlig(app)
    assert app.page.locator("#ok").inner_text().strip() == "Rigtigt!"
    assert app.page.locator("#spil .pop").count() >= 1
    assert app.page.locator("#spilFod .pill").count() == 0


# ---------- AK 2 ----------
def test_ak2_automatisk_videre_efter_1_2_s(app):
    app.aaben(lager=app.profil(who="stor"), ur=True)
    pg = app.page
    pg.evaluate("window.__klarTest.tempo(1200)")
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    assert pg.text_content("#taeller").startswith("1 af")
    pg.clock.run_for(1000)
    assert pg.text_content("#taeller").startswith("1 af")
    pg.clock.run_for(300)
    assert pg.text_content("#taeller").startswith("2 af")
    assert not overlay_synlig(app)


def test_ak2_sidste_runde_gaar_til_resultat(app):
    app.aaben(lager=app.profil(who="stor"))
    app.spil_igennem("hoved")
    assert app.vent("resultat")


# ---------- AK 3 ----------
@pytest.mark.parametrize("spil", ["talraekke", "anagram", "gitter", "nonogram"])
def test_ak3_forkert_og_vis_svar_uaendret(app, spil):
    app.aaben(lager=app.profil(levels={spil: NIVEAU.get(spil, 2)}))
    app.start_oevelse(spil)
    app.besvar(spil, False)
    assert app.page.locator("#spilFod .pill", has_text="Videre").count() == 1
    assert not overlay_synlig(app)


def test_ak3_tiden_loeber_ud(app):
    app.aaben(lager=app.profil(levels={"hoved": 1}), ur=True)
    app.start_oevelse("hoved")
    app.page.clock.run_for(8500)
    assert app.page.locator("#spilFod .pill", has_text="Videre").count() == 1
    assert not overlay_synlig(app)


# ---------- AK 4 ----------
def test_ak4_lukning_stopper_overgangen(app):
    app.aaben(lager=app.profil(who="stor"))
    pg = app.page
    pg.evaluate("window.__klarTest.tempo(600)")
    foer = app.lager()
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    pg.click("#luk")
    assert app.vent("hjem")
    pg.wait_for_timeout(900)
    assert app.vent("hjem") and not app.synlig("spil") and not app.synlig("resultat")
    assert app.lager() == foer


# ---------- AK 5 ----------
VIB = "window.__vib=[];navigator.vibrate=function(ms){window.__vib.push(ms);return true};"


def test_ak5_vibration_ved_rigtigt_svar(app):
    app.page.add_init_script(VIB)
    app.aaben(lager=app.profil(who="stor"))
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    vib = app.page.evaluate("window.__vib")
    assert len(vib) == 1 and 0 < vib[0] <= 40
    app.naeste()
    app.besvar("hoved", False)
    assert len(app.page.evaluate("window.__vib")) == 1


def test_ak5_uden_vibration_ingen_fejl(app):
    app.page.add_init_script("try{delete Navigator.prototype.vibrate}catch(e){}")
    app.aaben(lager=app.profil(who="stor"))
    app.spil_igennem("hoved")
    assert app.vent("resultat")


# ---------- AK 11–13 ----------
def lyde(app):
    return app.t("lydLog()")


def test_ak11_tone_ved_rigtigt_svar(app):
    app.aaben(lager=app.profil(who="lille"))
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    assert lyde(app) == ["rigtig"]
    app.naeste()
    app.besvar("hoved", False)
    assert lyde(app) == ["rigtig"]


@pytest.mark.parametrize("who,forventet", [("voksen", False), ("stor", True), ("lille", True)])
def test_ak12_standard_pr_spillertype(app, who, forventet):
    app.aaben(lager=app.profil(who=who), hash="fremgang")
    kontakt = app.page.get_by_role("switch", name="Lyd")
    assert kontakt.get_attribute("aria-checked") == str(forventet).lower()
    box = kontakt.bounding_box()
    assert box["width"] >= 44 and box["height"] >= 44


def test_ak12_kontakt_gemmes(app):
    app.aaben(lager=app.profil(who="voksen"), hash="fremgang")
    pg = app.page
    pg.get_by_role("switch", name="Lyd").click()
    assert pg.get_by_role("switch", name="Lyd").get_attribute("aria-checked") == "true"
    assert app.lager()["lyd"] is True
    pg.reload()
    assert pg.get_by_role("switch", name="Lyd").get_attribute("aria-checked") == "true"
    pg.goto(app.base_url + "/index.html?test")
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    assert lyde(app)[-1] == "rigtig"


def test_ak12_lyd_fra_spiller_intet(app):
    app.aaben(lager=dict(app.profil(who="lille"), lyd=False))
    app.start_oevelse("hoved")
    app.besvar("hoved", True)
    assert lyde(app) == []


def test_ak13_uden_web_audio(app):
    app.page.add_init_script("delete window.AudioContext; delete window.webkitAudioContext;")
    app.aaben(lager=app.profil(who="lille"))
    app.page.mouse.click(5, 5)
    app.spil_igennem("hoved")
    assert app.vent("resultat")


def test_ak13_ingen_lydfiler(app):
    hentet = []
    app.page.on("request", lambda r: hentet.append(r.url))
    app.aaben(lager=app.profil(who="lille"))
    app.spil_igennem("hoved")
    assert not [u for u in hentet if u.split("?")[0].endswith((".mp3", ".wav", ".ogg", ".m4a"))]


# ---------- AK 6–8 ----------
OBS = """window.__tal=[];document.addEventListener('DOMContentLoaded',()=>{new MutationObserver(()=>{const e=document.getElementById('resTal');
  if(e&&!document.getElementById('v-resultat').hidden&&window.__tal[window.__tal.length-1]!==e.textContent)window.__tal.push(e.textContent)})
  .observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['hidden']})});"""


def test_ak6_optaelling_og_ring(app):
    app.page.add_init_script(OBS)
    app.aaben(lager=app.profil(who="stor", levels={"hoved": 3}))
    n = app.spil_igennem("hoved", rigtige=3)
    vaerdier = app.page.evaluate("window.__tal")
    assert vaerdier[0] == "0" and vaerdier[-1] == "3", vaerdier
    assert [int(v) for v in vaerdier] == sorted(int(v) for v in vaerdier)
    andel = app.page.evaluate("""() => { const b = document.getElementById('resBue');
        const c = parseFloat(b.getAttribute('stroke-dasharray')); return 1 - parseFloat(getComputedStyle(b).strokeDashoffset) / c; }""")
    assert abs(andel - 3 / n) < 0.03, andel


def test_ak7_niveau_op_maerke(app):
    app.aaben(lager=app.profil(who="lille", levels={"hoved": 2}))
    app.spil_igennem("hoved")
    maerke = app.page.locator("#niveauOp")
    maerke.wait_for(state="visible")
    assert "Niveau op!" in maerke.inner_text() and "2 → 4" in maerke.inner_text()
    app.page.wait_for_function("window.__klarTest.lydLog().includes('niveau')")


def test_ak7_intet_maerke_uden_stigning(app):
    app.aaben(lager=app.profil(who="stor", levels={"hoved": 3}))
    app.spil_igennem("hoved", rigtige=2)
    app.page.wait_for_timeout(1200)
    assert not app.page.locator("#niveauOp").is_visible()
    assert "niveau" not in app.t("lydLog()")


def test_ak8_konfetti_ved_fejlfri(app):
    app.aaben(lager=app.profil(who="stor", levels={"hoved": 3}))
    app.spil_igennem("hoved")
    pg = app.page
    pg.wait_for_selector("canvas.konfetti", state="attached", timeout=3000)
    assert pg.locator("canvas.konfetti").evaluate("e => getComputedStyle(e).pointerEvents") == "none"
    pg.wait_for_selector("canvas.konfetti", state="detached", timeout=4000)


def test_ak8_ingen_konfetti_ved_fejl(app):
    app.aaben(lager=app.profil(who="stor", levels={"hoved": 3}))
    app.spil_igennem("hoved", rigtige=3)
    app.page.wait_for_timeout(1500)
    assert app.page.locator("canvas.konfetti").count() == 0


# ---------- AK 9–10 ----------
def _forbered_dag(app, who="stor", fejret=False):
    app.aaben(lager=app.profil(who=who))
    ids = app.t("dagens()")
    dage = {"2026-12-15": {"done": ["hoved"], "secs": 60}, "2026-12-14": {"done": ["hoved"], "secs": 60},
            "2026-12-16": {"done": ids[:2], "secs": 120}}
    if fejret:
        dage["2026-12-16"]["fejret"] = True
    app.page.evaluate("d => { const s = JSON.parse(localStorage.getItem('klar.v1')); s.days = d; localStorage.setItem('klar.v1', JSON.stringify(s)); }", dage)
    app.page.reload()
    return ids


def test_ak9_dagens_traening_er_klaret(app):
    ids = _forbered_dag(app)
    pg = app.page
    app.spil_igennem(ids[2])
    assert pg.inner_text("#resNaeste") == "Fortsæt"
    pg.click("#resNaeste")
    assert app.vent("dag")
    assert pg.inner_text("#v-dag h1") == "Dagens træning er klaret."
    pg.wait_for_function("document.getElementById('dagStreak').textContent === '3'")
    assert pg.locator("#dagUge .today.fyldt").count() == 1
    assert pg.locator("#dagUge > div").count() == 7
    assert "dag" in app.t("lydLog()")
    pg.click("#dagHjem")
    assert app.vent("hjem")


def test_ak9_ogsaa_via_til_forsiden(app):
    ids = _forbered_dag(app)
    app.spil_igennem(ids[2])
    app.page.click("#resHjem")
    assert app.vent("dag")


def test_ak10_kun_en_gang_pr_dag(app):
    ids = _forbered_dag(app)
    pg = app.page
    app.spil_igennem(ids[2])
    pg.click("#resNaeste")
    assert app.vent("dag")
    assert app.lager()["days"]["2026-12-16"].get("fejret") is True
    pg.click("#dagHjem")
    assert app.vent("hjem")
    app.spil_igennem(ids[0])
    assert pg.inner_text("#resNaeste") != "Fortsæt"
    pg.click("#resHjem")
    assert app.vent("hjem")


def test_ak10_allerede_fejret(app):
    ids = _forbered_dag(app, fejret=True)
    app.spil_igennem(ids[2])
    assert app.page.inner_text("#resNaeste") != "Fortsæt"


def test_ak9_ikke_ved_andre_oevelser(app):
    ids = _forbered_dag(app)
    andre = [s for s in spil_ids() if s not in ids]
    app.spil_igennem(andre[0])
    assert app.page.inner_text("#resNaeste") != "Fortsæt"


# ---------- AK 14 ----------
def test_ak14_reduceret_bevaegelse(app):
    app.page.emulate_media(reduced_motion="reduce")
    ids = _forbered_dag(app)
    pg = app.page
    app.start_oevelse(ids[2])
    app.besvar(ids[2], True)
    assert overlay_synlig(app)
    assert pg.locator("#ok").evaluate("e => getComputedStyle(e).opacity") == "1"
    app.naeste()                                   # den automatiske overgang sker stadig
    while not app.synlig("resultat"):
        app.svar_runde(ids[2], True)
    assert pg.locator("#resTal").get_attribute("data-faerdig") == "1"
    pg.wait_for_timeout(1300)
    assert pg.locator("canvas.konfetti").count() == 0
    pg.click("#resNaeste")
    assert app.vent("dag")
    assert pg.inner_text("#dagStreak") == "3"
    assert "dag" in app.t("lydLog()")


# ---------- AK 15 ----------
def test_ak15_uret_staar_stille_efter_svar(app):
    app.aaben(lager=app.profil(levels={"hoved": 3}), ur=True)
    pg = app.page
    pg.evaluate("window.__klarTest.tempo(5000)")
    app.start_oevelse("hoved")
    pg.clock.run_for(2000)
    app.besvar("hoved", True)
    foer = pg.locator(".urbar div").evaluate("e => e.style.width")
    pg.clock.run_for(3000)
    assert pg.locator(".urbar div").evaluate("e => e.style.width") == foer
    assert "Tiden er gået" not in pg.inner_text("#spil")


# ---------- AK 16 ----------
@pytest.mark.parametrize("tema,bg", [("light", "rgb(243, 241, 236)"), ("dark", "rgb(23, 27, 32)")])
def test_ak16_tema(app, tema, bg):
    app.page.emulate_media(color_scheme=tema)
    ids = _forbered_dag(app)
    pg = app.page
    app.spil_igennem(ids[2])
    assert pg.evaluate("getComputedStyle(document.body).backgroundColor") == bg
    ring = pg.locator(".res-dial").evaluate("e => getComputedStyle(e.querySelector('#resBue')).stroke")
    assert ring == pg.evaluate("getComputedStyle(document.querySelector('.big')).color")
    pg.click("#resNaeste")
    assert app.vent("dag")
    assert pg.evaluate("getComputedStyle(document.getElementById('v-dag')).color") != bg


@pytest.mark.parametrize("bredde", [360, 390])
def test_ak16_trykflader_og_bredde(app, bredde):
    app.page.set_viewport_size({"width": bredde, "height": 740})
    ids = _forbered_dag(app)
    pg = app.page
    app.spil_igennem(ids[2])
    for sel in ["#resNaeste", "#resHjem"]:
        b = pg.locator(sel).bounding_box()
        assert b["height"] >= 44 and b["width"] >= 44
    assert pg.evaluate("document.documentElement.scrollWidth") <= bredde
    pg.click("#resNaeste")
    assert app.vent("dag")
    b = pg.locator("#dagHjem").bounding_box()
    assert b["height"] >= 44
    assert pg.evaluate("document.documentElement.scrollWidth") <= bredde
