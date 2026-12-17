# Opgaver: Indbygget ordbog

Status: **Godkendt og gennemført 17.12.2026**

Bygger på `plan.md` (godkendt 17.12.2026). AK = acceptkriterie i `spec.md`.

Opgaverne laves i rækkefølge. Opgave 4 og 5 kan laves uafhængigt af hinanden (⇄). Finder en test en afvigelse fra spec'en, stopper jeg og beskriver den, før appen rettes.

---

- [x] **1. Byggescript**
  - **Beskrivelse:** `tools/byg_ordbog.py` henter Hunspell-filerne, bøjer regelmæssigt og via `al:`-felterne, filtrerer og skriver `ORDBOG3`, `ORDBOG4` og `ANAGRAM_EKSTRA` ind i `index.html` mellem faste markører. Ingen ændring i appens adfærd endnu.
  - **Filer:** `tools/byg_ordbog.py`, `index.html`
  - **AK:** 1, 3, 4, 8, 11 (data)
  - **Verificering:** scriptet kan køres to gange med samme resultat; ordantal og størrelse udskrives.

- [x] **2. Gennemgang af forkortelser**
  - **Beskrivelse:** gennemgå de 3- og 4-bogstavsord uden bøjningsmærker og læg forkortelser i udelukkelseslisten.
  - **Filer:** `tools/byg_ordbog.py`, `index.html`
  - **AK:** 3
  - **Verificering:** prøvelisten af egennavne og forkortelser findes ikke i ordbogen; du får udelukkelseslisten at se.

- [x] **3. Godkendelse i Ordkæde (test først)**
  - **Afvigelse (godkendt 17.12.2026):** ca. 200 ordbogsord indeholder C, Q, W, X eller Z, som manglede på Ordkædens tastatur. Tastaturet har nu hele alfabetet (29 bogstaver i 5 rækker).
  - **Beskrivelse:** `erOrdbogsord`, ny `gyldigtSkridt`, opdateret afvisningstest.
  - **Filer:** `index.html`, `tests/test_ordbog.py`, `tests/test_v2_ordkaede.py`
  - **AK:** 1, 2, 5, 6, 7
  - **Verificering:** testene for AK 1 og 7 fejler før og består efter.

- [x] **4. ⇄ Anagram (test først)**
  - **Filer:** `index.html`, `tests/test_ordbog.py`
  - **AK:** 8, 9
  - **Verificering:** testen for AK 8 fejler før og består efter; grundlagets anagramtests består.

- [x] **5. ⇄ Licens og dokumentation**
  - **Filer:** `ORDBOG-LICENS.md`, `README.md`, `tests/test_ordbog.py`
  - **AK:** 12
  - **Verificering:** testen for AK 12 består.

- [x] **6. Offline, størrelse og udgivelse**
  - **Beskrivelse:**
    - Offline-test med et ordbogsord og størrelsestest.
    - Cache-navnet tælles op til `klar-v9`.
    - Hele suiten køres tre gange.
    - Lægges op, når du har sagt ok.
  - **Filer:** `tests/test_ordbog.py`, `tests/test_lagring_pwa.py`, `sw.js`
  - **AK:** 10, 11 og alle
  - **Verificering:** alle tests består tre gange i træk; afslutningen gennemgår AK 1–12.
