"""AK 24: Logisk gitter (sudoku)."""
import pytest


@pytest.mark.parametrize("L", range(1, 9))
def test_ak24_entydig_loesning_og_faerre_givne(app, L):
    app.aaben(lager=app.profil())
    p = app.t(f"gitterParams({L})")
    assert p["N"] == (4 if L <= 4 else 6)
    assert (p["bh"], p["bw"]) == ((2, 2) if L <= 4 else (2, 3))
    res = app.page.evaluate(
        """([N,bh,bw,giv]) => { var T=window.__klarTest, out=[];
           for (var i=0;i<200;i++){ var s=T.genSudoku(N,bh,bw,giv);
             out.push([T.antalLoesninger(s.puz,N,bh,bw,2), s.puz.filter(x=>x).length,
                       s.puz.every((v,j)=>!v||v===s.sol[j])]); }
           return out; }""", [p["N"], p["bh"], p["bw"], p["giv"]])
    assert all(r[0] == 1 for r in res), "ikke entydig"
    assert all(r[2] for r in res), "givne tal passer ikke med løsningen"
    gns = sum(r[1] for r in res) / len(res)
    assert gns <= p["giv"] + 1.5, gns


def test_ak24_faerre_givne_med_niveauet(app):
    app.aaben(lager=app.profil())
    giv = [app.t(f"gitterParams({L})")["giv"] for L in range(1, 9)]
    assert giv[:4] == sorted(giv[:4], reverse=True) and giv[4:] == sorted(giv[4:], reverse=True)
    assert len(set(giv[:4])) == 4 and len(set(giv[4:])) == 4


def test_ak24_tastatur_slet_og_fejlmarkering(app):
    app.aaben(lager=app.profil(levels={"gitter": 1}))
    pg = app.page
    app.start_oevelse("gitter")
    sol = app.t("svar()")
    pad = pg.locator(".pad button")
    assert pad.all_inner_texts() == ["1", "2", "3", "4", "×"]

    class _C:
        def nth(self, i):
            return app.sudoku_celle(i, 16)
    celler = _C()
    tomme = [i for i in range(16) if "giv" not in celler.nth(i).get_attribute("class")]
    celler.nth(tomme[0]).click()
    pad.nth(0).click()
    assert celler.nth(tomme[0]).inner_text() == "1"
    pad.nth(4).click()
    assert celler.nth(tomme[0]).inner_text() == ""
    # Udfyld alt, med én forkert
    for n, i in enumerate(tomme):
        v = sol[i] if n else (sol[i] % 4) + 1
        celler.nth(i).click()
        pad.nth(v - 1).click()
    assert pg.locator(".sc.bad").count() >= 1
    assert "passer ikke" in pg.inner_text("#spil p")
    celler.nth(tomme[0]).click()
    pad.nth(sol[tomme[0]] - 1).click()
    assert pg.inner_text("#spil p") == "Rigtigt."
