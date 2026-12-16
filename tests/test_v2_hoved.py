"""Version 2 – AK 1–6: ur og tastesvar i hovedregning."""
import pytest

TID = {1: 8, 2: 8, 3: 10, 4: 10, 5: 12, 6: 12, 7: 15, 8: 15, 9: 20, 10: 20}


def tast(pg, tal):
    for ch in str(tal):
        pg.get_by_role("button", name=ch, exact=True).click()


def test_ak1_2_taltastatur_og_ok_laast(app):
    app.aaben(lager=app.profil(levels={"hoved": 3}))
    pg = app.page
    app.start_oevelse("hoved")
    assert pg.locator(".opts button").count() == 0
    knapper = pg.locator(".numpad button").all_inner_texts()
    assert sorted(knapper) == sorted([str(i) for i in range(10)] + ["Slet", "OK"])
    ok = pg.get_by_role("button", name="OK", exact=True)
    assert ok.is_disabled()
    tast(pg, 4)
    assert ok.is_enabled()
    pg.get_by_role("button", name="Slet", exact=True).click()
    assert ok.is_disabled()
    for b in pg.locator(".numpad button").all():
        box = b.bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44


def test_ak3_tidsgraense_pr_niveau(app):
    app.aaben(lager=app.profil())
    for L, sek in TID.items():
        assert app.t(f"hovedTid({L})") == sek


@pytest.mark.parametrize("L", [1, 5, 9])
def test_ak4_tiden_loeber_ud(app, L):
    app.aaben(lager=app.profil(levels={"hoved": L}), ur=True)
    pg = app.page
    app.start_oevelse("hoved")
    svar = app.t("svar()")
    pg.clock.run_for(TID[L] * 1000 - 500)
    assert pg.get_by_role("button", name="1", exact=True).is_enabled()
    pg.clock.run_for(700)
    assert pg.get_by_role("button", name="1", exact=True).is_disabled()
    assert f"det rigtige svar var {svar}" in pg.inner_text("#spil p")
    assert pg.locator("text=Videre").count() == 1


def test_ak4_timeout_taeller_som_forkert(app):
    app.aaben(lager=app.profil(levels={"hoved": 1}), ur=True)
    pg = app.page
    app.start_oevelse("hoved")
    for _ in range(6):
        pg.clock.run_for(8200)
        pg.click("text=Videre")
    assert app.vent("resultat")
    assert pg.inner_text("#resTal") == "0"


def test_ak5_forkert_og_rigtigt_tastet_svar(app):
    app.aaben(lager=app.profil(levels={"hoved": 4}))
    pg = app.page
    app.start_oevelse("hoved")
    svar = app.t("svar()")
    tast(pg, svar + 1)
    pg.get_by_role("button", name="OK", exact=True).click()
    assert f"det rigtige svar var {svar}" in pg.inner_text("#spil p")
    pg.click("text=Videre")
    svar = app.t("svar()")
    tast(pg, svar)
    pg.get_by_role("button", name="OK", exact=True).click()
    assert pg.inner_text("#spil p") == "Rigtigt."


@pytest.mark.parametrize("who", ["stor", "lille"])
def test_ak6_boern_uden_ur_og_tastatur(app, who):
    app.aaben(lager=app.profil(who=who), ur=True)
    pg = app.page
    app.start_oevelse("hoved")
    assert pg.locator(".numpad").count() == 0
    assert pg.locator(".opts button").count() == 4
    assert pg.locator(".urbar").count() == 0
    pg.clock.run_for(60000)
    assert pg.locator(".opts button:not([disabled])").count() == 4


def test_hele_oevelsen_med_tastesvar(app):
    app.aaben(lager=app.profil(levels={"hoved": 2}))
    n = app.spil_igennem("hoved")
    assert app.page.inner_text("#resTal") == str(n)
