"""Version 2 – AK 18: Ordkæde."""
import pytest

SKRIDT = {"voksen": [2, 2, 3, 3, 4, 5], "barn": [2, 2, 3, 3]}


def test_ak18_ordgrundlag(app):
    app.aaben(lager=app.profil())
    voksen = app.t("ordkaedeOrd('voksen')")
    barn = app.t("kaedeBarn()")
    tre = [w for w in voksen if len(w) == 3]
    assert len(voksen) >= 350 and len(set(voksen)) == len(voksen)
    assert {len(w) for w in voksen} == {3, 4}
    assert len(barn) >= 60 and set(barn) <= set(tre)
    tast = set("ABDEFGHIJKLMNOPRSTUVYÆØÅ")
    assert set("".join(voksen)) <= tast, set("".join(voksen)) - tast


@pytest.mark.parametrize("who,maks", [("voksen", 6), ("stor", 4), ("lille", 4)])
def test_ak18_opgaver(app, who, maks):
    app.aaben(lager=app.profil())
    res = app.page.evaluate(
        """([who, maks]) => { var T = window.__klarTest, barn = new Set(T.kaedeBarn()), out = [];
          for (var L = 1; L <= maks; L++) { var par = new Set();
            for (var i = 0; i < 300; i++) { var o = T.ordkaedeOpgave(who, L), k = o.kaede, f = [];
              if (k[0] !== o.start || k[k.length-1] !== o.slut) f.push('ender');
              for (var j = 1; j < k.length; j++) if (!T.gyldigtSkridt(k[j-1], k[j], who)) f.push('skridt ' + k[j-1] + '>' + k[j]);
              if (who !== 'voksen' && !k.every(w => barn.has(w))) f.push('ikke børneord');
              if (f.length) out.push([L, f, k]);
              par.add(o.start + o.slut); out.push(['n', L, k.length - 1, o.start.length]); }
            out.push(['par', L, par.size]); }
          return out; }""", [who, maks])
    fejl = [r for r in res if r[0] not in ("n", "par")]
    assert fejl == [], fejl[:5]
    forventet = SKRIDT["voksen" if who == "voksen" else "barn"]
    for L in range(1, maks + 1):
        laengder = {r[2] for r in res if r[0] == "n" and r[1] == L}
        bogstaver = {r[3] for r in res if r[0] == "n" and r[1] == L}
        assert laengder == {forventet[L - 1]}, (L, laengder)
        assert bogstaver == ({3} if who != "voksen" or L <= 2 else {4}), (L, bogstaver)
        par = next(r[2] for r in res if r[0] == "par" and r[1] == L)
        assert par >= 30, (L, par)


def test_ak18_gyldigt_skridt(app):
    app.aaben(lager=app.profil())
    assert app.t("gyldigtSkridt('KAT','HAT','voksen')")
    assert not app.t("gyldigtSkridt('KAT','HAV','voksen')")      # to bogstaver skiftet
    assert not app.t("gyldigtSkridt('KAT','KAX','voksen')")      # ikke et ord
    assert not app.t("gyldigtSkridt('HUND','HUNDE','voksen')")
    assert app.t("gyldigtSkridt('KAT','HAT','lille')")


def _start(app, L=1, who="voksen"):
    app.aaben(lager=app.profil(who=who, levels={"ordkaede": L}))
    app.start_oevelse("ordkaede")
    return app.t("svar()")


def test_ak18_ugyldigt_ord_afvises_uden_fejl(app):
    kaede = _start(app)
    pg = app.page
    start = kaede[0]
    # find et bogstav, der ikke giver et ord
    for ch in "ÆØÅYJV":
        kandidat = ch + start[1:]
        if not app.t(f"gyldigtSkridt('{start}','{kandidat}','voksen')") and kandidat != start:
            break
    pg.locator(".kd-ord.aktiv .kd-b").nth(0).click()
    pg.locator(".kd-tast").get_by_role("button", name=kandidat[0], exact=True).click()
    assert "ikke i ordlisten" in pg.inner_text("#spil p")
    assert pg.locator(".kd-liste .kd-ord").count() == 1
    assert pg.locator("text=Videre").count() == 0
    # rigtig kæde bagefter giver stadig "Rigtigt"
    for fra, til in zip(kaede, kaede[1:]):
        i = next(j for j in range(len(fra)) if fra[j] != til[j])
        pg.locator(".kd-ord.aktiv .kd-b").nth(i).click()
        pg.locator(".kd-tast").get_by_role("button", name=til[i], exact=True).click()
    assert pg.inner_text("#spil p").startswith("Rigtigt.")


def test_ak18_anden_gyldig_kaede_godkendes_og_fortryd(app):
    kaede = _start(app, L=2)
    pg = app.page
    # Tag en omvej: gå til et nabo-ord, der ikke er i den foreslåede kæde, fortryd, og løs så.
    nabo = app.page.evaluate("""([a, k]) => { var T = window.__klarTest, ws = T.ordkaedeOrd('voksen');
        return ws.find(w => T.gyldigtSkridt(a, w, 'voksen') && !k.includes(w)); }""", [kaede[0], kaede])
    i = next(j for j in range(3) if kaede[0][j] != nabo[j])
    pg.locator(".kd-ord.aktiv .kd-b").nth(i).click()
    pg.locator(".kd-tast").get_by_role("button", name=nabo[i], exact=True).click()
    assert pg.locator(".kd-liste .kd-ord").count() == 2
    pg.click(".kd-fortryd")
    assert pg.locator(".kd-liste .kd-ord").count() == 1
    # Alternativ kæde: find en anden korteste vej via JS-BFS uden om kædens første mellemord, hvis den findes
    alt = app.page.evaluate("""([k]) => { var T = window.__klarTest, ws = T.ordkaedeOrd('voksen').filter(w => w.length === 3);
        var a = k[0], b = k[k.length-1], forbudt = k[1], prev = {}, q = [a]; prev[a] = null;
        while (q.length) { var u = q.shift(); if (u === b) break;
          ws.forEach(v => { if (!(v in prev) && v !== forbudt && T.gyldigtSkridt(u, v, 'voksen')) { prev[v] = u; q.push(v); } }); }
        if (!(b in prev)) return null; var o = []; for (var x = b; x !== null; x = prev[x]) o.unshift(x); return o; }""", [kaede])
    brug = alt or kaede
    for fra, til in zip(brug, brug[1:]):
        j = next(x for x in range(3) if fra[x] != til[x])
        pg.locator(".kd-ord.aktiv .kd-b").nth(j).click()
        pg.locator(".kd-tast").get_by_role("button", name=til[j], exact=True).click()
    assert pg.inner_text("#spil p").startswith("Rigtigt.")


def test_ak18_vis_svar(app):
    kaede = _start(app, L=3)
    app.page.click("text=Vis svar")
    assert " → ".join(kaede) in app.page.inner_text("#spil p")
    assert app.page.locator(".kd-liste .kd-ord").count() == len(kaede)


@pytest.mark.parametrize("who", ["voksen", "lille"])
def test_ak18_kan_spilles_igennem(app, who):
    app.aaben(lager=app.profil(who=who, levels={"ordkaede": 3}))
    n = app.spil_igennem("ordkaede", rigtige=1)
    assert app.page.inner_text("#resTal") == "1"


def test_ak18_trykflader(app):
    app.page.set_viewport_size({"width": 360, "height": 780})
    _start(app, L=4)
    for b in app.page.locator(".kd-tast button, .kd-b").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44
