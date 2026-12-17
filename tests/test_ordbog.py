"""Ordbog – AK 1–12 (specs/ordbog/spec.md)."""
import pathlib
import re

import pytest

from conftest import ROD

BOEJNINGER = ["HUSE", "KATS", "LYSE", "GODT", "KØBT", "HØRT"]
UREGELMAESSIG = ["GIK", "FIK", "GAV", "KOM", "SOV", "DRAK", "STOD", "SAD"]
IKKE_ORD = ["AASE", "ATP", "GPS", "DVD", "CPR", "BMX", "TORS", "XII", "QXZ", "ØØØØ"]


def ordbog(app):
    return set(app.t("ordbog3()")) | set(app.t("ordbog4()"))


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak1_boejninger_og_datid(app, who):
    app.aaben(lager=app.profil())
    for w in BOEJNINGER + UREGELMAESSIG:
        assert app.t(f"erOrdbogsord('{w}')"), w
        if who == "voksen" or len(w) == 3:
            fra = ("X" if w[0] != "X" else "Y") + w[1:]
            # et skridt fra et ord, der adskiller sig med ét bogstav
            naboer = [v for v in app.t(f"naboerI('{w}')") if v != w]
            assert naboer, w
            assert app.t(f"gyldigtSkridt('{naboer[0]}','{w}','{who}')"), (naboer[0], w, who)


def test_ak2_alle_listeord_godkendes(app):
    app.aaben(lager=app.profil())
    for w in app.t("ordkaedeOrd('voksen')"):
        assert app.t(f"erOrdbogsord('{w}')"), w


def test_ak3_egennavne_og_forkortelser_afvises(app):
    app.aaben(lager=app.profil())
    for w in IKKE_ORD:
        assert not app.t(f"erOrdbogsord('{w}')"), w
    alle = ordbog(app)
    assert all(set(w) & set("AEIOUYÆØÅ") for w in alle)
    assert all(re.fullmatch(r"[A-ZÆØÅ]+", w) for w in alle)


def test_ak4_samme_ordbog_for_alle(app):
    app.aaben(lager=app.profil())
    assert app.t("erOrdbogsord('SKID')")
    for who in ("voksen", "stor", "lille"):
        assert app.t(f"gyldigtSkridt('SKUD','SKID','{who}')") == (who == "voksen")  # børn: kun 3 bogstaver
    assert app.t("gyldigtSkridt('LUS','LUN','lille')")


def test_ak5_ukendt_ord_afvises_venligt(app):
    app.aaben(lager=app.profil(levels={"ordkaede": 1}))
    pg = app.page
    app.start_oevelse("ordkaede")
    start = app.t("svar()")[0]
    for ch in "QXZÆØÅYJV":
        kandidat = ch + start[1:]
        if not app.t(f"erOrdbogsord('{kandidat}')"):
            break
    else:
        pytest.skip("intet ikke-ord fundet")
    if ch not in pg.locator(".kd-tast").inner_text():
        pytest.skip("bogstavet findes ikke på tastaturet")
    pg.locator(".kd-ord.aktiv .kd-b").nth(0).click()
    pg.locator(".kd-tast").get_by_role("button", name=ch, exact=True).click()
    assert "ikke i ordlisten" in pg.inner_text("#spil p")
    assert pg.locator("text=Videre").count() == 0


@pytest.mark.parametrize("who,maks", [("voksen", 6), ("lille", 4)])
def test_ak6_opgaver_kun_fra_listen(app, who, maks):
    app.aaben(lager=app.profil())
    res = app.page.evaluate("""([who, maks]) => { var T = window.__klarTest, liste = new Set(who === 'voksen' ? T.ordkaedeOrd('voksen') : T.kaedeBarn()), fejl = [];
        for (var L = 1; L <= maks; L++) for (var i = 0; i < 300; i++) { var o = T.ordkaedeOpgave(who, L);
          o.kaede.forEach(w => { if (!liste.has(w)) fejl.push([L, w]); }); }
        return fejl; }""", [who, maks])
    assert res == []


def test_ak7_kaede_gennem_ordbogsord(app):
    app.aaben(lager=app.profil(levels={"ordkaede": 1}))
    pg = app.page
    app.start_oevelse("ordkaede")
    kaede = app.t("svar()")
    liste = set(app.t("ordkaedeOrd('voksen')"))
    # find en omvej: start -> X -> (et ord i kæden) hvor X kun står i ordbogen
    omvej = app.page.evaluate("""([k, liste]) => { var T = window.__klarTest, L = new Set(liste);
        for (var j = 1; j < k.length; j++) { var maal = k[j];
          var kand = T.naboerI(k[0]).filter(x => !L.has(x) && T.gyldigtSkridt(x, maal, 'voksen'));
          if (kand.length) return [kand[0], j]; }
        return null; }""", [kaede, sorted(liste)])
    if not omvej:
        pytest.skip("ingen omvej i denne opgave")
    via, j = omvej
    sti = [kaede[0], via] + kaede[j:]
    for fra, til in zip(sti, sti[1:]):
        i = next(x for x in range(len(fra)) if fra[x] != til[x])
        pg.locator(".kd-ord.aktiv .kd-b").nth(i).click()
        pg.locator(".kd-tast").get_by_role("button", name=til[i], exact=True).click()
    assert pg.inner_text("#spil p").startswith("Rigtigt.")


def test_ak8_alternativt_anagram_fra_ordbogen(app):
    app.aaben(lager=app.profil())
    ekstra = app.t("ANAGRAM_EKSTRA")
    assert len(ekstra) >= 20
    for w, alts in list(ekstra.items())[:40]:
        for a in alts:
            assert sorted(a) == sorted(w) and a != w
            assert app.t(f"anagramOk('{w}','{a}')"), (w, a)
    w = next(iter(ekstra))
    ikke = "".join(reversed(w))
    if ikke not in ekstra[w] and ikke != w and not app.t(f"erOrdbogsord('{ikke}')"):
        assert not app.t(f"anagramOk('{w}','{ikke}')")


def test_ak9_tidligere_godkendte_anagrammer(app):
    app.aaben(lager=app.profil())
    assert app.t("anagramOk('SLOT','LOTS')")
    assert app.t("anagramOk('SLOT','SLOT')")
    assert not app.t("anagramOk('SLOT','TOLS')")


def test_ak11_stoerrelse(app):
    import subprocess
    foer = len(subprocess.run(["git", "-C", str(ROD), "show", "62e2d45:index.html"], capture_output=True, check=True).stdout)
    nu = (ROD / "index.html").stat().st_size
    assert nu - foer <= 150 * 1024, (foer, nu)


def test_ak11_forsiden_vises_hurtigt(app):
    import time
    t0 = time.monotonic()
    app.aaben(lager=app.profil())
    assert app.vent("hjem")
    assert time.monotonic() - t0 < 2.0


def test_ak12_licens():
    lic = (ROD / "ORDBOG-LICENS.md").read_text(encoding="utf-8")
    assert "Stavekontrolden" in lic and "MPL" in lic and "GPL" in lic
    assert "ORDBOG-LICENS.md" in (ROD / "README.md").read_text(encoding="utf-8")


def test_alle_ordbogens_bogstaver_findes_paa_tastaturet(app):
    app.aaben(lager=app.profil(levels={"ordkaede": 3}))
    app.start_oevelse("ordkaede")
    taster = set(app.page.locator(".kd-tast button").all_inner_texts())
    assert set("".join(ordbog(app))) <= taster
    assert len(taster) == 29
