"""AK 19–21: Anagram, Find ordet og ordlister."""
import math

import pytest


def ord_af(app, who):
    return [o["w"] for o in app.t(f"ordliste('{who}')")]


# ---------- AK 21 ----------
def test_ak21_barn_10_12_faar_aldrig_voksenord(app):
    app.aaben(lager=app.profil())
    lille, stor, voksen = set(ord_af(app, "lille")), set(ord_af(app, "stor")), set(ord_af(app, "voksen"))
    voksen_kun = voksen - lille
    assert not (stor & voksen_kun), sorted(stor & voksen_kun)
    mellem = stor - lille
    assert len(mellem) >= 50, "mellemlisten mangler eller er for kort"


def test_ak21_barn_7_9_kun_boerneord(app):
    app.aaben(lager=app.profil())
    assert set(ord_af(app, "lille")).isdisjoint(set(ord_af(app, "voksen")) - set(ord_af(app, "lille")))


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak21_ingen_gentagelse_og_nok_ord_pr_niveau(app, who):
    app.aaben(lager=app.profil())
    LEN = app.t("LEN")[who]
    runder = 5 if who == "voksen" else 3
    for L in range(1, len(LEN) + 1):
        lo, hi = LEN[L - 1]
        pool = [w for w in ord_af(app, who) if lo <= len(w) <= hi]
        assert len(set(pool)) >= runder, (who, L, pool)
        valgt = app.t(f"vaelgOrd('{who}', {L}, {len(set(pool))})")
        assert len(set(valgt)) == len(valgt)
        assert all(lo <= len(w) <= hi for w in valgt)


# ---------- AK 19 ----------
def test_ak19_bogstaver_aldrig_i_rigtig_raekkefoelge(app):
    app.aaben(lager=app.profil())
    for w in sorted(set(ord_af(app, "voksen") + ord_af(app, "stor"))):
        for _ in range(3):
            bl = app.t(f"blandOrd('{w}')")
            assert sorted(bl) == sorted(w)
            if len(set(w)) > 1:
                assert "".join(bl) != w


def test_ak19_alternativt_anagram_godkendes(app):
    app.aaben(lager=app.profil())
    assert app.t("anagramOk('SLOT','LOTS')")
    assert app.t("anagramOk('SLOT','SLOT')")
    assert not app.t("anagramOk('SLOT','TOLS')")
    assert not app.t("anagramOk('SLOT','SLIP')")


def test_ak19_kategori_og_fjern_bogstav(app):
    app.aaben(lager=app.profil())
    pg = app.page
    app.start_oevelse("anagram")
    assert pg.inner_text("#spil p").startswith("Kategori: ")
    pg.locator(".tile").first.click()
    assert pg.locator(".tile.used").count() == 1
    pg.locator(".slot").first.click()
    assert pg.locator(".tile.used").count() == 0
    assert "empty" in pg.locator(".slot").first.get_attribute("class")


# ---------- AK 20 ----------
@pytest.mark.parametrize("L", [1, 2, 3, 5])
def test_ak20_manglende_og_snydebogstaver(app, L):
    app.aaben(lager=app.profil())
    for w in ord_af(app, "voksen")[:60]:
        o = app.t(f"findordOpgave('{w}', {L})")
        mangler = [w[i] for i, fast in enumerate(o["fixed"]) if not fast]
        assert len(mangler) == math.ceil(len(w) / 2)
        bank = list(o["bank"])
        for ch in mangler:
            bank.remove(ch)
        assert len(bank) == (3 if L >= 3 else 2)
        assert not set(bank) & set(mangler)
