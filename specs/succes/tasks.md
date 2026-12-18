# Opgaver: Tydeligere succes

Status: **Godkendt og gennemført 18.12.2026**

Bygger på `plan.md` (godkendt 18.12.2026). AK = acceptkriterie i `spec.md`.

**Rækkefølge**
- Opgave 1–2 laves først.
- Opgave 3, 4 og 5 kan derefter laves uafhængigt af hinanden (⇄).
- Opgave 6–7 laves til sidst.

Finder en test en afvigelse fra spec'en, stopper jeg og beskriver den, før appen rettes.

---

- [x] **1. Tempo og testtilpasning**
  - **Beskrivelse:** `AUTO_MS` og `__klarTest.tempo()`. `conftest` sætter tempo 150 og venter på næste runde ved rigtigt svar. De eksisterende tests, der trykker "Videre" efter rigtigt svar, tilpasses. Endnu ingen synlig ændring.
  - **Filer:** `index.html`, `tests/conftest.py`, berørte testfiler
  - **AK:** forudsætning
  - **Verificering:** hele den eksisterende suite består uændret.

- [x] **2. Rundesucces (test først)**
  - **Beskrivelse:** `videre(ok, element)` med overlay, pop og automatisk videre. Alle 11 øvelser giver deres element med.
  - **Filer:** `index.html`, `tests/test_succes.py`, `tests/conftest.py`
  - **AK:** 1, 2, 3, 4
  - **Verificering:** testene fejler før og består efter; hele suiten består.

- [x] **3. ⇄ Lyd og vibration (test først)**
  - **Beskrivelse:** lydmotor, opstart ved første tryk, `lydLog`, `S.lyd` med standard pr. spillertype, kontakt under Fremgang og vibration.
  - **Filer:** `index.html`, `tests/test_succes.py`
  - **AK:** 5, 11, 12, 13
  - **Verificering:** testene fejler før og består efter.

- [x] **4. ⇄ Resultatskærm (test først)**
  - **Beskrivelse:** optælling, ring, "Niveau op!" og konfetti.
  - **Filer:** `index.html`, `tests/test_succes.py`
  - **AK:** 6, 7, 8
  - **Verificering:** testene fejler før og består efter.

- [x] **5. ⇄ "Dagens træning er klaret" (test først)**
  - **Beskrivelse:** visningen `#v-dag`, registrering af `fejret` og knapperne på resultatskærmen.
  - **Filer:** `index.html`, `tests/test_succes.py`
  - **AK:** 9, 10
  - **Verificering:** testene fejler før og består efter.

- [x] **6. Reduceret bevægelse, ur, tema og trykflader**
  - **Filer:** `index.html`, `tests/test_succes.py`, `tests/test_lagring_pwa.py`
  - **AK:** 14, 15, 16
  - **Verificering:** testene består; skærmbilleder i lyst og mørkt tema sendes til dig.

- [x] **7. Udgivelse**
  - Note: version 2's gennemspilningstest (AK 16) er tilpasset, så den lukker "Dagens træning er klaret", når skærmen dukker op. Det er en direkte følge af AK 9.
  - **Beskrivelse:**
    - Cache-navnet tælles op til `klar-v11`.
    - Hele suiten køres tre gange.
    - Lægges op, når du har sagt ok.
  - **Filer:** `sw.js`
  - **AK:** alle
  - **Verificering:** alle tests består tre gange i træk; du tjekker lyd og vibration på telefonen.
