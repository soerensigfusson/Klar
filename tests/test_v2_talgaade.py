"""Version 2 – AK 19: Talgåde."""
import pytest

OPS = {"lille": ["+", "−"], "stor": ["+", "−", "×"], "voksen": ["+", "−", "×", "÷"]}
ANTAL = {"lille": 3, "stor": 4, "voksen": 4}
MAKSMAAL = {"lille": 20, "stor": 50}


@pytest.mark.parametrize("who,maks", [("voksen", 6), ("stor", 4), ("lille", 4)])
def test_ak19_opgaver(app, who, maks):
    app.aaben(lager=app.profil())
    res = app.page.evaluate(
        """([who, maks]) => { var T = window.__klarTest, out = [];
          for (var L = 1; L <= maks; L++) for (var i = 0; i < 300; i++) {
            var o = T.talgaadeOpgave(who, L), f = [];
            if (!o) { out.push([L, ['ingen opgave']]); continue; }
            // gennemfør løsningen trin for trin på en kopi af tallene
            var pulje = o.tal.slice();
            o.loesning.forEach(s => { var [a, op, b, r] = s;
              var ia = pulje.indexOf(a); if (ia < 0) f.push('mangler ' + a); else pulje.splice(ia, 1);
              var ib = pulje.indexOf(b); if (ib < 0) f.push('mangler ' + b); else pulje.splice(ib, 1);
              if (T.tgRegn(a, op, b) !== r) f.push('regning');
              if (r < 0 || !Number.isInteger(r)) f.push('negativ/brøk');
              if (!o.regnearter.includes(op)) f.push('regneart ' + op);
              pulje.push(r); });
            if (pulje.length !== 1 || pulje[0] !== o.maal) f.push('når ikke målet');
            if (o.loesning.length !== o.tal.length - 1) f.push('bruger ikke alle tal');
            out.push([L, f, o.tal.length, o.maal, o.regnearter.join('')]);
          } return out; }""", [who, maks])
    fejl = [r for r in res if r[1]]
    assert fejl == [], fejl[:5]
    for L, _, n, maal, ops in res:
        assert n == ANTAL[who]
        assert ops == "".join(OPS[who])
        if who in MAKSMAAL:
            assert maal <= MAKSMAAL[who]
    if who == "voksen":
        gns = [sum(r[3] for r in res if r[0] == L) / 300 for L in range(1, 7)]
        assert gns == sorted(gns), gns       # måltallet vokser med niveauet


def test_ak19_division_kun_naar_den_gaar_op(app):
    app.aaben(lager=app.profil())
    assert app.t("tgRegn(12,'÷',4)") == 3
    assert app.t("tgRegn(12,'÷',5)") is None
    assert app.t("tgRegn(3,'−',5)") is None
    assert app.t("tgRegn(5,'−',5)") == 0


def _start(app, who="voksen", L=1):
    app.aaben(lager=app.profil(who=who, levels={"talgaade": L}))
    app.start_oevelse("talgaade")
    return app.t("svar()")


def test_ak19_negativ_afvises_uden_fejl_og_fortryd(app):
    o = _start(app, "lille", 2)
    pg = app.page
    tal = pg.locator(".tg-tal .tg-b")
    tekster = [int(x) for x in tal.all_inner_texts()]
    lav, hoej = tekster.index(min(tekster)), tekster.index(max(tekster))
    if min(tekster) != max(tekster):
        tal.nth(lav).click(); pg.locator(".tg-ops button", has_text="−").click(); tal.nth(hoej).click()
        assert "negativt" in pg.inner_text("#spil p")
        assert pg.locator(".tg-tal .tg-b").count() == 3
    # et lovligt trin og fortryd
    tal.nth(0).click(); pg.locator(".tg-ops button", has_text="+").click(); tal.nth(1).click()
    assert pg.locator(".tg-tal .tg-b").count() == 2
    assert pg.locator(".tg-log div").count() == 1
    pg.get_by_role("button", name="Fortryd", exact=True).click()
    assert pg.locator(".tg-tal .tg-b").count() == 3
    assert sorted(int(x) for x in pg.locator(".tg-tal .tg-b").all_inner_texts()) == sorted(o["tal"])
    assert pg.locator("text=Videre").count() == 0


def test_ak19_ikke_maalet(app):
    o = _start(app, "stor", 1)
    pg = app.page
    # læg alt sammen; er det tilfældigvis målet, så gang i stedet det første par
    total = sum(o["tal"])
    for _ in range(3):
        tal = pg.locator(".tg-tal .tg-b")
        tal.nth(0).click(); pg.locator(".tg-ops button", has_text="+").click(); tal.nth(1).click()
    if total != o["maal"]:
        assert pg.inner_text("#spil p") == "Ikke målet – fortryd og prøv igen."
        assert pg.locator("text=Videre").count() == 0


def test_ak19_vis_svar(app):
    o = _start(app, "voksen", 3)
    app.page.click("text=Vis svar")
    assert app.page.locator(".tg-log div").count() == len(o["loesning"])
    assert app.page.locator("text=Videre").count() == 1


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak19_kan_spilles_igennem(app, who):
    app.aaben(lager=app.profil(who=who, levels={"talgaade": 3}))
    app.spil_igennem("talgaade", rigtige=2)
    assert app.page.inner_text("#resTal") == "2"


def test_ak19_trykflader(app):
    app.page.set_viewport_size({"width": 360, "height": 780})
    _start(app, "voksen", 6)
    for b in app.page.locator(".tg-b, .tg-ops button").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44
