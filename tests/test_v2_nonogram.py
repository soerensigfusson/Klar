"""Version 2 – AK 20: Nonogram."""
import pytest

STR_VOKSEN = [5, 5, 6, 6, 8, 8, 9, 9]


def test_ak20_hints(app):
    app.aaben(lager=app.profil())
    assert app.t("ngHints([1,1,0,1,0,0,1,1,1])") == [2, 1, 3]
    assert app.t("ngHints([0,0,0])") == [0]


def test_ak20_linjeloeser_genkender_flertydighed(app):
    app.aaben(lager=app.profil())
    # Et 2×2-diagonalmønster har to løsninger og må ikke kunne løses entydigt.
    assert app.t("linjeLoes([[1],[1]],[[1],[1]],2)") is None
    assert app.t("linjeLoes([[2],[1]],[[2],[1]],2)") == [[1, 1], [1, 0]]


def _brute_unik(rows, cols, n):
    import itertools
    sols = 0
    def hints(line):
        o, k = [], 0
        for v in line:
            if v: k += 1
            elif k: o.append(k); k = 0
        if k: o.append(k)
        return o or [0]
    linjer = [l for l in itertools.product([0, 1], repeat=n)]
    kand = [[l for l in linjer if hints(l) == r] for r in rows]
    for g in itertools.product(*kand):
        if all(hints([g[r][c] for r in range(n)]) == cols[c] for c in range(n)):
            sols += 1
            if sols > 1:
                return False
    return sols == 1


@pytest.mark.parametrize("L", range(1, 9))
def test_ak20_voksenopgaver_entydige(app, L):
    app.aaben(lager=app.profil())
    res = app.page.evaluate("""L => { var T = window.__klarTest, out = [];
        for (var i = 0; i < 200; i++) { var o = T.nonogramOpgave('voksen', L), g = T.linjeLoes(o.raekker, o.kolonner, o.N);
          out.push([o.N, !!g && JSON.stringify(g) === JSON.stringify(o.loesning)]); }
        return out; }""", L)
    assert {r[0] for r in res} == {STR_VOKSEN[L - 1]}
    assert all(r[1] for r in res)
    if L <= 2:  # krydstjek med udtømmende søgning på små gitre
        for _ in range(10):
            o = app.t(f"nonogramOpgave('voksen', {L})")
            assert _brute_unik(o["raekker"], o["kolonner"], o["N"])


@pytest.mark.parametrize("stoerrelse", [4, 5])
def test_ak20_boernefigurer_entydige_og_navngivne(app, stoerrelse):
    app.aaben(lager=app.profil())
    figurer = app.page.evaluate("""n => { var T = window.__klarTest, lib = n === 4 ? T.NG_FIG4 : T.NG_FIG5;
        return lib.map(f => { var g = f.g.map(r => r.split('').map(ch => ch === '#' ? 1 : 0));
          var rows = g.map(T.ngHints), cols = g[0].map((_, c) => T.ngHints(g.map(x => x[c])));
          var l = T.linjeLoes(rows, cols, n);
          return [f.navn, f.g.length, f.g.every(r => r.length === n), !!l && JSON.stringify(l) === JSON.stringify(g)]; }); }""",
        stoerrelse)
    assert len(figurer) >= 12
    for navn, h, bredde_ok, entydig in figurer:
        assert h == stoerrelse and bredde_ok, navn
        assert entydig, navn
        assert navn.split(" ")[0] in ("en", "et")


@pytest.mark.parametrize("who", ["stor", "lille"])
def test_ak20_boern_stoerrelser_og_navn(app, who):
    app.aaben(lager=app.profil())
    for L, n in [(1, 4), (3, 4), (4, 5), (6, 5)]:
        o = app.t(f"nonogramOpgave('{who}', {L})")
        assert o["N"] == n and o["navn"]


def test_ak20_trykcyklus(app):
    app.aaben(lager=app.profil(levels={"nonogram": 1}))
    pg = app.page
    app.start_oevelse("nonogram")
    c = pg.locator(".ng-c").first
    c.click(); assert "f" in c.get_attribute("class").split()
    c.click(); assert "x" in c.get_attribute("class").split() and c.inner_text() == "×"
    c.click(); assert c.get_attribute("class") == "ng-c" and c.inner_text() == ""


def test_ak20_barn_ser_figurens_navn(app):
    app.aaben(lager=app.profil(who="lille", levels={"nonogram": 2}))
    app.start_oevelse("nonogram")
    sol = app.t("svar()")
    n = len(sol)
    for r in range(n):
        for k in range(n):
            if sol[r][k]:
                app.page.locator(".ng-c").nth(r * n + k).click()
    tekst = app.page.inner_text("#spil p")
    assert tekst.startswith("Rigtigt – det er ") and tekst.endswith("!")


@pytest.mark.parametrize("who,L", [("voksen", 8), ("stor", 5)])
def test_ak20_kan_spilles_igennem(app, who, L):
    app.aaben(lager=app.profil(who=who, levels={"nonogram": L}))
    app.spil_igennem("nonogram", rigtige=1)
    assert app.page.inner_text("#resTal") == "1"


@pytest.mark.parametrize("bredde", [360, 390])
def test_ak20_feltstoerrelse(app, bredde):
    app.page.set_viewport_size({"width": bredde, "height": 800})
    app.aaben(lager=app.profil(levels={"nonogram": 8}))
    app.start_oevelse("nonogram")
    # værste tilfælde for et 9×9-gitter: fem tal i en rækkes hint
    app.page.evaluate("""() => { const rk = document.querySelector('.ng-rk'); rk.textContent = '';
        for (let i = 0; i < 5; i++) { const s = document.createElement('span'); s.textContent = '1'; rk.appendChild(s); } }""")
    for c in app.page.locator(".ng-c").all()[:9]:
        box = c.bounding_box()
        assert box["width"] >= 30 and box["height"] >= 30, box
    assert app.page.evaluate("document.documentElement.scrollWidth") <= bredde
