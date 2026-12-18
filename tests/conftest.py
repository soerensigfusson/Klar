"""Fælles opsætning for Klars browsertests.

Testene kører appen fra en lokal webserver i telefonstørrelse med fast dato,
fast tidszone og fast tilfældighed, så samme test altid giver samme opgaver.
"""
import functools
import http.server
import json
import pathlib
import socketserver
import threading

import pytest
from playwright.sync_api import sync_playwright

ROD = pathlib.Path(__file__).resolve().parent.parent


def _index():
    return (ROD / "index.html").read_text(encoding="utf-8")


def spil_ids():
    """Øvelsernes id'er i den rækkefølge, de står i GAMES."""
    import re
    blok = re.search(r"var GAMES=\{(.*?)\n\};", _index(), re.S).group(1)
    return re.findall(r"^\s*(\w+):\{navn:", blok, re.M)


def omraader():
    """Liste af grupper af øvelser, som AREAS i appen."""
    import re, json as _j
    blok = re.search(r"var AREAS=(\[.*?\]);", _index()).group(1)
    return _j.loads(blok.replace("'", '"'))
FAST_TID = "2026-12-16T20:30:00+01:00"  # onsdag aften
TEMPO = 150  # ms før automatisk videre i testene (appen bruger 1200)

# Erstatter Math.random med en forudsigelig generator (mulberry32).
SEED_SCRIPT = """
(function(){
  var s = %d >>> 0;
  Math.random = function(){
    s = (s + 0x6D2B79F5) >>> 0;
    var t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
})();
"""


class _StilleHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def base_url():
    handler = functools.partial(_StilleHandler, directory=str(ROD))
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler) as srv:
        srv.daemon_threads = True
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        yield f"http://127.0.0.1:{srv.server_address[1]}"
        srv.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def context(browser):
    ctx = browser.new_context(
        viewport={"width": 390, "height": 844},
        locale="da-DK",
        timezone_id="Europe/Copenhagen",
        service_workers="block",
    )
    # Ingen netadgang ud af huset: skrifttyper falder tilbage til systemskrift.
    ctx.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
    yield ctx
    ctx.close()


class App:
    """Hjælper omkring én side med appen."""

    def __init__(self, page, base_url):
        self.page = page
        self.base_url = base_url
        self.fejl = []
        self.ur = False
        page.on("pageerror", lambda e: self.fejl.append(str(e)))
        page.on("console", lambda m: m.type == "error" and self.fejl.append(m.text))

    # ---------- opstart ----------
    def aaben(self, lager=None, hash="", seed=1, tid=FAST_TID, test=True, ur=False):
        """Åbn appen med et givet lager. lager=None betyder helt ny bruger.

        ur=True installerer et styrbart ur (page.clock.run_for), så tidsgrænser kan testes.
        """
        pg = self.page
        pg.add_init_script(SEED_SCRIPT % seed)
        if lager is not None:
            pg.add_init_script(
                "try{if(!sessionStorage.getItem('klar.init')){"
                "localStorage.setItem('klar.v1', %s);"
                "sessionStorage.setItem('klar.init','1')}}catch(e){}"
                % json.dumps(json.dumps(lager))
            )
        pg.add_init_script("window.__klarTempo = %d" % TEMPO)
        self.ur = ur
        if ur:
            pg.clock.install(time=tid)
        elif tid:
            pg.clock.set_fixed_time(tid)
        url = self.base_url + "/index.html" + ("?test" if test else "") + (("#" + hash) if hash else "")
        pg.goto(url)
        return self

    def profil(self, who="voksen", levels=None, days=None, start="mellem"):
        return {"levels": levels or {}, "days": days or {}, "profile": {"who": who, "start": start}}

    # ---------- adgang ----------
    def t(self, udtryk):
        return self.page.evaluate("window.__klarTest." + udtryk)

    def lager(self):
        return self.page.evaluate("JSON.parse(localStorage.getItem('klar.v1')||'null')")

    def vent(self, view, timeout=3000):
        """Vent til en visning er synlig (skift via #adresse sker asynkront)."""
        try:
            self.page.locator(f"#v-{view}:not([hidden])").wait_for(timeout=timeout)
            return True
        except Exception:
            return False

    def synlig(self, view):
        return self.page.locator(f"#v-{view}:not([hidden])").count() == 1

    def sudoku_celle(self, i, antal):
        """Sudoku-felt nr. i i række-orden (DOM'en er ordnet efter bokse)."""
        n = int(round(antal ** 0.5))
        return self.page.get_by_label(f"Række {i // n + 1}, kolonne {i % n + 1}", exact=True)

    # ---------- spil ----------
    def start_oevelse(self, spil):
        self.page.click(f".lib button[data-game={spil}]")

    def svar_runde(self, spil, rigtigt=True):
        """Besvar den aktuelle runde rigtigt eller forkert, og gå videre."""
        self.besvar(spil, rigtigt)
        self.naeste()

    def besvar(self, spil, rigtigt=True):
        """Besvar den aktuelle runde uden at gå videre."""
        pg = self.page
        if spil == "hoved" and pg.locator(".numpad").count():
            svar = self.t("svar()")
            for ch in str(svar if rigtigt else svar + 1):
                pg.get_by_role("button", name=ch, exact=True).click()
            pg.get_by_role("button", name="OK", exact=True).click()
        elif spil in ("talraekke", "hoved"):
            svar = self.t("svar()")
            knapper = pg.locator(".opts button")
            tekster = [x.replace("−", "-") for x in knapper.all_inner_texts()]
            for i, txt in enumerate(tekster):
                if (int(txt) == svar) == rigtigt:
                    knapper.nth(i).click()
                    break
        elif spil in ("anagram", "findord"):
            if not rigtigt:
                pg.click("text=Vis svar")
            else:
                ordet = self.t("svar()")
                faste = pg.locator(".slot")
                for i, ch in enumerate(ordet):
                    if "fix" in (faste.nth(i).get_attribute("class") or ""):
                        continue
                    pg.locator(".tile:not(.used)", has_text=ch).first.click()
        elif spil == "gitter":
            if not rigtigt:
                pg.click("text=Vis løsning")
            else:
                sol = self.t("svar()")
                pad = pg.locator(".pad button")
                for i, v in enumerate(sol):
                    c = self.sudoku_celle(i, len(sol))
                    if "giv" in (c.get_attribute("class") or ""):
                        continue
                    c.click()
                    pad.nth(v - 1).click()
        elif spil == "ordkaede":
            if not rigtigt:
                pg.click("text=Vis svar")
            else:
                kaede = self.t("svar()")
                for fra, til in zip(kaede, kaede[1:]):
                    i = next(j for j in range(len(fra)) if fra[j] != til[j])
                    pg.locator(".kd-ord.aktiv .kd-b").nth(i).click()
                    pg.locator(".kd-tast").get_by_role("button", name=til[i], exact=True).click()
        elif spil == "talgaade":
            if not rigtigt:
                pg.click("text=Vis svar")
            else:
                o = self.t("svar()")
                for a, op, b, _r in o["loesning"]:
                    tal = pg.locator(".tg-tal .tg-b")
                    tekster = tal.all_inner_texts()
                    ia = tekster.index(str(a))
                    tal.nth(ia).click()
                    pg.locator(".tg-ops button", has_text=op).click()
                    ib = next(i for i, t in enumerate(tekster) if t == str(b) and i != ia)
                    tal.nth(ib).click()
        elif spil == "nonogram":
            if not rigtigt:
                pg.click("text=Vis løsning")
            else:
                sol = self.t("svar()")
                celler = pg.locator(".ng-c")
                n = len(sol)
                for r in range(n):
                    for k in range(n):
                        if sol[r][k]:
                            celler.nth(r * n + k).click()
        elif spil == "rotation":
            pg.wait_for_selector(".rot-valg button", timeout=10000)
            rigtig = self.t("svar()")
            valg = rigtig if rigtigt else (rigtig + 1) % 4
            pg.locator(".rot-valg button").nth(valg).click()
        elif spil == "moenster":
            pg.wait_for_selector("text=Tjek", timeout=20000)
            felter = self.t("svar()")
            n = pg.locator(".cell").count()
            valgte = felter if rigtigt else [i for i in range(n) if i not in felter][: len(felter)]
            for i in valgte:
                pg.locator(".cell").nth(i).click()
            pg.click("text=Tjek")
        elif spil == "raekke":
            pg.wait_for_selector("text=Tryk felterne", timeout=30000)
            seq = self.t("svar()")
            if rigtigt:
                for i in seq:
                    pg.locator(".cell").nth(i).click()
            else:
                forkert = next(i for i in range(9) if i != seq[0])
                pg.locator(".cell").nth(forkert).click()

    def naeste(self):
        """Gå videre efter et svar: tryk "Videre", eller vent på den automatiske overgang."""
        pg = self.page
        foer = pg.text_content("#taeller")
        if self.ur and not pg.locator("#spilFod .pill").count():
            pg.clock.run_for(2000)
        pg.wait_for_function(
            """f => !document.getElementById('v-resultat').hidden
                 || document.getElementById('taeller').textContent !== f
                 || !!document.querySelector('#spilFod .pill')""", arg=foer, timeout=10000)
        videre = pg.locator("#spilFod .pill")
        if videre.count() and not self.synlig("resultat"):
            videre.click()

    def spil_igennem(self, spil, rigtige=None):
        """Spil en hel øvelse. rigtige = antal rigtige runder (standard: alle)."""
        self.start_oevelse(spil)
        runde = 0
        while not self.synlig("resultat"):
            ok = rigtige is None or runde < rigtige
            self.svar_runde(spil, ok)
            runde += 1
        self.vent_resultat()
        return runde

    def vent_resultat(self):
        """Vent til resultatskærmens optælling er færdig."""
        self.page.wait_for_function(
            "() => !document.getElementById('v-resultat').hidden && document.getElementById('resTal').dataset.faerdig === '1'",
            timeout=10000)


@pytest.fixture
def app(context, base_url):
    page = context.new_page()
    a = App(page, base_url)
    yield a
    assert a.fejl == [], "Fejl i konsollen: %s" % a.fejl
