# Opgaver: Klar – grundlag

Status: **Godkendt 16.12.2026**

Bygger på `plan.md` (godkendt 16.12.2026). AK = acceptkriterie i `spec.md`.

Rækkefølge: opgave 1–2 skal laves først. Opgave 3–11 kan derefter laves uafhængigt af hinanden (markeret ⇄). Opgave 12–13 laves til sidst.

Finder en test en afvigelse fra spec'en, stopper jeg og beskriver den, før appen rettes.

---

- [x] **1. Testadgang bag `?test`**
  - **Beskrivelse:**
    - Saml de rene funktioner fra plan.md (ordvalg, generatorer og niveauberegning).
    - Læg dem på `window.__klarTest`, men kun når adressen indeholder `?test`.
    - Ingen ændring i, hvordan appen opfører sig.
  - **Filer:** `index.html`
  - **AK:** forudsætning for 2, 15, 17–24
  - **Verificering:** `__klarTest` findes med `?test` og ikke uden; et manuelt gennemløb af alle 7 øvelser giver ingen fejl i konsollen.

- [x] **2. Testopsætning**
  - **Beskrivelse:**
    - `conftest.py` med lokal webserver, telefonstørrelse, fast tid (`page.clock`) og fast tilfældighed.
    - Hjælpere til at sætte lager og spillertype og til at klikke en øvelse igennem med rigtige eller forkerte svar.
    - `requirements-dev.txt`.
  - **Filer:** `tests/conftest.py`, `requirements-dev.txt`
  - **AK:** forudsætning for alle
  - **Verificering:** en røgtest (forsiden indlæses uden fejl i konsollen) passerer to gange i træk med samme resultat.

- [x] **3. ⇄ Start og spillervalg**
  - **Filer:** `tests/test_start.py`
  - **AK:** 1, 2, 3, 4
  - **Verificering:** testene passerer.

- [x] **4. ⇄ Forside**
  - **Filer:** `tests/test_forside.py`
  - **AK:** 5, 6, 7, 8, 9
  - **Verificering:** testene passerer.

- [x] **5. ⇄ Fælles øvelsesforløb**
  - **Filer:** `tests/test_oevelse_faelles.py`
  - **AK:** 10, 11, 12, 13, 14, 15, 16
  - **Verificering:** testene passerer.

- [x] **6. ⇄ Hukommelse**
  - **Filer:** `tests/test_hukommelse.py`
  - **AK:** 17, 18
  - **Verificering:** testene passerer.

- [x] **7. Mellemliste til barn 10–12 år (test først)**
  - **Beskrivelse:**
    - Skriv først testen for AK 21, og bekræft, at den fejler, fordi 10–12 år i dag får voksenord.
    - Tilføj `ORD_MELLEM`, ret ordvalget og godkendelsen af alternative anagrammer.
  - **Filer:** `index.html`, `tests/test_ord.py`
  - **AK:** 21
  - **Verificering:** testen fejler før og passerer efter; du godkender ordlisten.

- [x] **8. ⇄ Øvrige ordtests**
  - **Filer:** `tests/test_ord.py`
  - **AK:** 19, 20
  - **Verificering:** testene passerer. Laves efter opgave 7, fordi de deler fil, men er ellers uafhængig.

- [x] **9. ⇄ Tal**
  - **Afvigelse fundet og rettet (godkendt 16.12.2026):** barn 7–9 år fik 3- og 4-tabellen på niveau 8. Rettet til kun 2-, 5- og 10-tabellen, som AK 23 kræver.
  - **Filer:** `tests/test_tal.py`
  - **AK:** 22, 23
  - **Verificering:** testene passerer.

- [x] **10. ⇄ Logisk gitter**
  - **Filer:** `tests/test_gitter.py`
  - **AK:** 24
  - **Verificering:** testene passerer, og 200 gitre pr. niveau har hver præcis én løsning.

- [x] **11. ⇄ Fremgang**
  - **Filer:** `tests/test_fremgang.py`
  - **AK:** 25, 26, 27
  - **Verificering:** testene passerer.

- [x] **12. Lagring, installation og offline**
  - **Beskrivelse:** tests for lager, gammelt format, manifest, offline, opdatering og tema. Cache-navnet tælles op til `klar-v5`.
  - **Filer:** `tests/test_lagring_pwa.py`, `sw.js`
  - **AK:** 28, 29, 30, 31, 32, 33
  - **Verificering:** testene passerer. AK 30 og 31 tjekkes også manuelt på din telefon efter udgivelse.

- [ ] **13. Samlet kørsel, dokumentation og udgivelse**
  - **Beskrivelse:**
    - Kør hele testsuiten tre gange i træk for at fange ustabile tests.
    - Tilføj et afsnit om testene i README.
    - Commit og push til `main`, når du har sagt ok.
  - **Filer:** `README.md`
  - **AK:** alle
  - **Verificering:** alle tests passerer tre gange i træk; afslutningen gennemgår AK 1–33 med den test, der dækker hvert.
