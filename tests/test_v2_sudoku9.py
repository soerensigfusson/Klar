"""Version 2 – AK 7–11: 9×9-sudoku."""
import pytest

GIV = {9: 36, 10: 32, 11: 28, 12: 25}


@pytest.mark.parametrize("giv", [36, 32, 28, 25])
def test_ak9_entydig_9x9_og_hurtig(app, giv):
    app.aaben(lager=app.profil())
    res = app.page.evaluate(
        """giv => { var T=window.__klarTest, out=[];
           for (var i=0;i<50;i++){ var t0=performance.now(), s=T.genSudoku(9,3,3,giv), ms=performance.now()-t0;
             out.push([T.antalLoesninger(s.puz,9,3,3,2), s.puz.filter(x=>x).length, ms,
                       s.puz.every((v,j)=>!v||v===s.sol[j]), T.antalLoesninger(s.sol,9,3,3,2)]); }
           return out; }""", giv)
    assert all(r[0] == 1 for r in res), "ikke entydig"
    assert all(r[3] and r[4] == 1 for r in res)
    andel_praecis = sum(r[1] == giv for r in res) / len(res)
    assert andel_praecis >= 0.9, [r[1] for r in res]
    assert max(r[2] for r in res) < 1000, max(r[2] for r in res)


def test_ak7_hoejeste_niveau_voksen_og_barn(app):
    app.aaben(lager=app.profil(levels={"gitter": 12}), hash="fremgang")
    assert "Niveau 12 af 12" in app.page.locator("#niveauer .lv", has_text="Logisk gitter").inner_text()
    app.page.goto(app.base_url + "/index.html?test")
    for L in range(9, 13):
        p = app.t(f"gitterParams({L})")
        assert (p["N"], p["bh"], p["bw"], p["giv"]) == (9, 3, 3, GIV[L])


@pytest.mark.parametrize("who", ["stor", "lille"])
def test_ak7_boern_hoejst_8(app, who):
    app.aaben(lager=app.profil(who=who, levels={"gitter": 12}), hash="fremgang")
    assert "Niveau 8 af 8" in app.page.locator("#niveauer .lv", has_text="Logisk gitter").inner_text()


@pytest.mark.parametrize("L", [9, 12])
def test_ak8_en_runde_og_kan_loeses(app, L):
    app.aaben(lager=app.profil(levels={"gitter": L}))
    app.start_oevelse("gitter")
    assert app.page.inner_text("#taeller") == "1 af 1"
    assert app.page.locator(".sc").count() == 81
    assert app.page.locator(".sc.giv").count() == GIV[L]
    app.page.click("#luk")
    n = app.spil_igennem("gitter")
    assert n == 1 and app.page.inner_text("#resTal") == "1"


def test_ak10_fremhaev_samme_tal_kun_i_9x9(app):
    app.aaben(lager=app.profil(levels={"gitter": 9}))
    pg = app.page
    app.start_oevelse("gitter")
    sol = app.t("svar()")
    # vælg et givet felt
    givne = [i for i in range(81) if "giv" in app.sudoku_celle(i, 81).get_attribute("class")]
    i = givne[0]
    app.sudoku_celle(i, 81).click()
    v = sol[i]
    samme = [j for j in givne if sol[j] == v]
    assert pg.locator(".sc.same").count() == len(samme)
    # skriv samme tal i et tomt felt → det fremhæves også
    tom = next(j for j in range(81) if j not in givne and sol[j] == v)
    app.sudoku_celle(tom, 81).click()
    pg.locator(".pad button").nth(v - 1).click()
    assert pg.locator(".sc.same").count() == len(samme) + 1
    pg.click("#luk")
    # 6×6: ingen fremhævning
    pg.evaluate("localStorage.setItem('klar.v1', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('klar.v1')), {levels: Object.assign(JSON.parse(localStorage.getItem('klar.v1')).levels, {gitter: 5})})))")
    pg.goto(app.base_url + "/index.html?test")
    app.start_oevelse("gitter")
    sol = app.t("svar()")
    tom = next(j for j in range(36) if "giv" not in app.sudoku_celle(j, 36).get_attribute("class"))
    app.sudoku_celle(tom, 36).click()
    pg.locator(".pad button").nth(sol[tom] - 1).click()
    assert pg.locator(".sc.same").count() == 0


@pytest.mark.parametrize("bredde", [360, 390])
def test_ak11_tastatur_og_feltstoerrelse(app, bredde):
    app.page.set_viewport_size({"width": bredde, "height": 800})
    app.aaben(lager=app.profil(levels={"gitter": 10}))
    pg = app.page
    app.start_oevelse("gitter")
    taster = pg.locator(".pad button")
    assert taster.all_inner_texts() == [str(i) for i in range(1, 10)] + ["×"]
    for b in taster.all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44
    for c in pg.locator(".sc").all()[:9]:
        box = c.bounding_box()
        assert box["width"] >= 30 and box["height"] >= 30
    assert pg.evaluate("document.documentElement.scrollWidth") <= bredde
