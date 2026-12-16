"""Version 2 – fælles: AK 15, 16, 21, 22."""
import math

from conftest import spil_ids


def forventet_start(maks, start, barn):
    f = {"let": 0, "mellem": 0.3 if barn else 0.4, "svaer": 0.5 if barn else 0.7}[start]
    return max(1, math.floor(maks * f + 0.5))


def test_ak22_manglende_niveauer_faar_startniveau(app):
    # Lager fra en ældre version: spilleren har kun niveauer for nogle øvelser.
    gammel = {"levels": {"moenster": 2, "hoved": 9}, "days": {"2026-12-15": {"done": ["hoved"], "secs": 60}},
              "profile": {"who": "voksen", "start": "svaer"}}
    app.aaben(lager=gammel)
    games = app.t("GAMES")
    lv = app.lager()["levels"]
    assert lv["moenster"] == 2 and lv["hoved"] == 9          # eksisterende niveauer røres ikke
    for spil in spil_ids():
        if spil not in gammel["levels"]:
            assert lv[spil] == forventet_start(games[spil]["max"], "svaer", False), spil
    assert app.lager()["days"] == gammel["days"]


def test_ak22_barn_faar_boerneniveau(app):
    app.aaben(lager={"levels": {}, "days": {}, "profile": {"who": "lille", "start": "mellem"}})
    games, kmax = app.t("GAMES"), app.t("KMAX")
    lv = app.lager()["levels"]
    for spil in spil_ids():
        maks = kmax.get(spil, games[spil]["max"])
        assert lv[spil] == forventet_start(maks, "mellem", True), spil
