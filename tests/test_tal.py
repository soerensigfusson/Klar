"""AK 22–23: Talrækker og Hovedregning."""
import re

import pytest

MAKS = {"voksen": 10, "stor": 8, "lille": 8}


def serie(app, kind, who, L, n):
    return app.t(f"serie('{kind}', '{who}', {L}, {n})")


def tjek_faelles(rows, L):
    for r in rows:
        assert any(max(1, L - 2) <= t <= L for t in r["tiers"]), (L, r)
    for a, b in zip(rows, rows[1:]):
        assert a["type"] != b["type"], (a, b)


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak22_talraekker(app, who):
    app.aaben(lager=app.profil())
    for L in range(1, MAKS[who] + 1):
        rows = serie(app, "tal", who, L, 120)
        tjek_faelles(rows, L)
        for r in rows:
            data, svar = r["data"], r["svar"]
            ans = data[-1]
            assert len(data) >= 5
            assert all(float(x).is_integer() for x in data)
            alle = [ans] + svar
            assert len(alle) == 4 and len(set(alle)) == 4


@pytest.mark.parametrize("who", ["voksen", "stor", "lille"])
def test_ak23_hovedregning(app, who):
    app.aaben(lager=app.profil())
    for L in range(1, MAKS[who] + 1):
        rows = serie(app, "hoved", who, L, 120)
        tjek_faelles(rows, L)
        for r in rows:
            tekst, ans = r["data"][0], r["data"][1]
            alle = [ans] + r["svar"]
            assert len(set(alle)) == 4, r
            assert all(v >= 0 for v in alle), r
            assert float(ans).is_integer()
            # Kontrollér selve regnestykket
            udtryk = tekst.replace("−", "-").replace("×", "*").replace(" : ", " // ")
            if "%" not in tekst:
                assert eval(udtryk) == ans, tekst


def test_ak23_barn_7_9_regnearter(app):
    app.aaben(lager=app.profil())
    for L in range(1, 9):
        for r in serie(app, "hoved", "lille", L, 120):
            tekst = r["data"][0]
            assert ":" not in tekst
            if "×" in tekst:
                assert L >= 7, (L, tekst)
                a, b = [int(x) for x in tekst.split(" × ")]
                assert a in (2, 5, 10) or b in (2, 5, 10), (L, tekst)


def test_ak23_intet_ur(app):
    # Version 2 (AK 1–6) giver voksne ur og tastesvar; for børn gælder G-AK 23 fortsat.
    app.aaben(lager=app.profil(who="stor"))
    app.start_oevelse("hoved")
    assert app.page.locator(".opts button").count() == 4
    assert not re.search(r"\d+\s*sek", app.page.inner_text("#v-spil"))
