"""Version 2 – AK 17: Rumlig rotation."""
import pytest

STR = {"voksen": [4, 5, 5, 6, 6, 7, 8, 9], "barn": [4, 4, 5, 5, 6, 7]}


@pytest.mark.parametrize("who,maks", [("voksen", 8), ("stor", 6), ("lille", 6)])
def test_ak17_opgaver(app, who, maks):
    app.aaben(lager=app.profil())
    res = app.page.evaluate(
        """([who, maks]) => { var T = window.__klarTest, fejl = [];
          for (var L = 1; L <= maks; L++) for (var i = 0; i < 300; i++) {
            var o = T.rotationOpgave(who, L), n = o.figur.length;
            var drej = o.valg.map(v => T.kanDrejesTil(o.figur, v));
            var spejl = o.valg.map(v => T.kanDrejesTil(T.fSpejl(o.figur), v));
            var keys = o.valg.map(v => JSON.stringify(v));
            if (o.valg.length !== 4) fejl.push(['antal', L]);
            if (drej.filter(Boolean).length !== 1 || !drej[o.rigtig]) fejl.push(['rigtig', L]);
            if (new Set(keys).size !== 4) fejl.push(['ens', L]);
            if (o.valg.some(v => v.length !== n)) fejl.push(['størrelse', L]);
            var forkerte = o.valg.filter((v, j) => j !== o.rigtig);
            var forkSpejl = spejl.filter((s, j) => j !== o.rigtig);
            if (who === 'voksen' && L >= 3 && !forkSpejl.every(Boolean)) fejl.push(['skal være spejl', L]);
            if (who !== 'voksen' && forkSpejl.some(Boolean)) fejl.push(['spejl for barn', L]);
            if (o.skjul !== (who === 'voksen' && L >= 5)) fejl.push(['skjul', L]);
            if (i === 0) fejl.push(['n', L, n]);
          } return fejl; }""", [who, maks])
    stoerrelser = {r[1]: r[2] for r in res if r[0] == "n"}
    fejl = [r for r in res if r[0] != "n"]
    assert fejl == [], fejl[:10]
    forventet = STR["voksen" if who == "voksen" else "barn"]
    assert [stoerrelser[L] for L in range(1, maks + 1)] == forventet


def test_ak17_skjult_figur_for_voksne_fra_niveau_5(app):
    app.aaben(lager=app.profil(levels={"rotation": 5}), ur=True)
    pg = app.page
    app.start_oevelse("rotation")
    assert pg.locator(".rot-top .fig").count() == 1
    assert pg.locator(".rot-valg button").count() == 0
    pg.clock.run_for(2600)
    assert pg.locator(".rot-top .fig").count() == 0
    assert pg.locator(".rot-skjult").count() == 1
    assert pg.locator(".rot-valg button").count() == 4


@pytest.mark.parametrize("who", ["voksen", "lille"])
def test_ak17_figur_synlig_under_svar(app, who):
    app.aaben(lager=app.profil(who=who, levels={"rotation": 4}))
    pg = app.page
    app.start_oevelse("rotation")
    assert pg.locator(".rot-top .fig").count() == 1 and pg.locator(".rot-valg button").count() == 4


@pytest.mark.parametrize("who", ["voksen", "stor"])
def test_ak17_kan_spilles_igennem(app, who):
    app.aaben(lager=app.profil(who=who, levels={"rotation": 6}))
    n = app.spil_igennem("rotation", rigtige=2)
    assert app.page.inner_text("#resTal") == "2"
    assert app.page.inner_text("#resAf") == f"af {n} rigtige"


def test_ak17_trykflader(app):
    app.page.set_viewport_size({"width": 360, "height": 780})
    app.aaben(lager=app.profil(levels={"rotation": 2}))
    app.start_oevelse("rotation")
    for b in app.page.locator(".rot-valg button").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44
