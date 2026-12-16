def test_forsiden_indlaeses_uden_fejl(app):
    app.aaben(lager=app.profil())
    assert app.vent("hjem")
    assert app.page.inner_text("#hilsen") == "God aften."


def test_testadgang_findes_kun_med_test(app):
    app.aaben(lager=app.profil(), test=False)
    assert app.page.evaluate("typeof window.__klarTest") == "undefined"
    app.page.goto(app.base_url + "/index.html?test")
    assert app.page.evaluate("typeof window.__klarTest") == "object"
