# Opgaver: Klar – version 2

Status: **Godkendt og gennemført 16.12.2026**

Bygger på `plan.md` (godkendt 16.12.2026). AK = acceptkriterie i version 2's `spec.md`.

**Rækkefølge**
- Opgave 1 laves først.
- Derefter kan sporene A–D laves uafhængigt af hinanden (markeret ⇄). Inden for et spor laves opgaverne i rækkefølge.
- Opgave 12–13 laves til sidst.

**Udgivelse:** der er tre udgivelsespunkter (🚀). Hvert kræver dit ok, og hele testsuiten skal bestå først.

Finder en test en afvigelse fra spec'en, stopper jeg og beskriver den, før appen rettes.

---

- [x] **1. Fælles fundament**
  - **Beskrivelse:**
    - `runder(id, niveau)`.
    - Nye øvelser uden gemt niveau får startniveau ved indlæsning.
    - Grundlagets tests henter listen over øvelser fra `GAMES` i stedet for at regne med 7.
    - Hjælper til styring af uret i testene.
  - **Filer:** `index.html`, `tests/conftest.py`, `tests/test_start.py`, `tests/test_forside.py`, `tests/test_oevelse_faelles.py`, `tests/test_fremgang.py`
  - **AK:** 22 og forudsætning for resten
  - **Verificering:** testen for AK 22 skrives først og fejler; bagefter består hele den eksisterende suite stadig.

### Spor A – Ur og tastesvar ⇄
- [x] **2. Taltastatur og nedtælling for voksne (test først)**
  - **Filer:** `index.html`, `tests/test_v2_hoved.py`, `tests/conftest.py`
  - **AK:** 1, 2, 3, 4, 5, 6
  - **Verificering:** testene fejler før og består efter. 🚀 *Udgivelsespunkt 1 (efter dit ok).*

### Spor B – 9×9-sudoku ⇄
- [x] **3. Hurtig sudoku-løser**
  - **Beskrivelse:** omskriv løser og generator med bitmasker; ingen synlig ændring.
  - **Filer:** `index.html`, `tests/test_v2_sudoku9.py`
  - **AK:** 9
  - **Verificering:** grundlagets gittertests består stadig; 50 9×9-gitre pr. niveau er entydige og laves hver på under 1 sekund.

- [x] **4. 9×9-niveauer, fremhævning og tastatur**
  - **Filer:** `index.html`, `tests/test_v2_sudoku9.py`
  - **AK:** 7, 8, 10, 11
  - **Verificering:** testene består; felterne er mindst 30 px og tasterne mindst 44 px.

### Spor C – Påmindelse ⇄
- [x] **5. Diskret påmindelse på forsiden (test først)**
  - **Filer:** `index.html`, `tests/test_v2_paamindelse.py`
  - **AK:** 12, 13, 14
  - **Verificering:** testene fejler før og består efter. 🚀 *Udgivelsespunkt 2: opgave 3–5 (efter dit ok).*

### Spor D – Nye øvelser ⇄
Hver af opgave 6–11 tilføjer sin øvelse til `GAMES`, biblioteket og `svar_runde` i testene.

- [x] **6. Rumlig rotation**
  - **Beskrivelse:** figurgenerator, normalform og spejlingstjek, svarmuligheder pr. spillertype, skjult figur for voksne fra niveau 5.
  - **Filer:** `index.html`, `tests/test_v2_rotation.py`, `tests/conftest.py`
  - **AK:** 17
  - **Verificering:** 300 opgaver pr. niveau og spillertype opfylder AK 17; øvelsen kan spilles igennem.

- [x] **7. Ordkæde: ordliste**
  - Godkendt 16.12.2026: 505 ord (230 på 3 bogstaver, heraf 83 børneord; 275 på 4 bogstaver).
  - **Beskrivelse:** ca. 350 danske ord på 3–4 bogstaver plus en børnevenlig 3-bogstavs-delmængde.
  - **Filer:** `index.html`, `tests/test_v2_ordkaede.py`
  - **AK:** 18 (ordgrundlag)
  - **Verificering:** test af, at grafen giver nok opgaver på alle niveauer; **du godkender listen**.

- [x] **8. Ordkæde: opgaver og skærm**
  - **Beskrivelse:** graf, bredde-først søgning, bogstavtastatur, afvisning uden fejl og "Vis svar".
  - **Filer:** `index.html`, `tests/test_v2_ordkaede.py`, `tests/conftest.py`
  - **AK:** 18
  - **Verificering:** 300 opgaver pr. niveau opfylder AK 18; en alternativ kæde godkendes; øvelsen kan spilles igennem.

- [x] **9. Talgåde**
  - **Beskrivelse:** generator og løser, trinvis skærm, fortryd, "Ikke målet" og "Vis svar".
  - **Filer:** `index.html`, `tests/test_v2_talgaade.py`, `tests/conftest.py`
  - **AK:** 19
  - **Verificering:** 300 opgaver pr. niveau og spillertype opfylder AK 19; øvelsen kan spilles igennem.

- [x] **10. Nonogram: linjeløser og voksenopgaver**
  - **Afvigelse (godkendt 16.12.2026):** 10×10 kunne ikke holde 30 px pr. felt på 360 px bredde. Niveau 7–8 er nu 9×9; spec AK 20 er opdateret.
  - **Filer:** `index.html`, `tests/test_v2_nonogram.py`
  - **AK:** 20 (voksne)
  - **Verificering:** 200 opgaver pr. niveau løses entydigt; gitterstørrelser pr. niveau.

- [x] **11. Nonogram: børnefigurer og skærm**
  - Figurerne er godkendt 16.12.2026: 14 på 4×4 og 14 på 5×5, alle entydige.
  - **Beskrivelse:** ca. 24 håndlavede figurer, trykcyklus, automatisk tjek og figurens navn.
  - **Filer:** `index.html`, `tests/test_v2_nonogram.py`, `tests/conftest.py`
  - **AK:** 20
  - **Verificering:** alle figurer løses entydigt; øvelsen kan spilles igennem; **du ser figurerne**.

### Afslutning
- [x] **12. Bibliotek og dagens forslag med 11 øvelser**
  - **Filer:** `index.html`, `tests/test_v2_faelles.py`
  - **AK:** 15
  - **Verificering:** 11 knapper i 4 grupper; dagens forslag over 30 dage har tre forskellige områder og bruger alle 11 øvelser.

- [x] **13. Samlet kvalitet og udgivelse**
  - **Beskrivelse:**
    - Alle 11 øvelser spilles igennem for alle spillertyper.
    - Offline-testen udvides, og der tjekkes tema, trykflader og at børn aldrig har ur.
    - Cache-navnet tælles op (`klar-v8`; v6 og v7 blev brugt ved udgivelsespunkt 1 og 2).
    - Hele suiten køres tre gange, og README opdateres.
  - **Filer:** `tests/test_v2_faelles.py`, `tests/test_lagring_pwa.py`, `sw.js`, `README.md`
  - **AK:** 16, 21 og alle
  - **Verificering:** alle tests består tre gange i træk; afslutningen gennemgår AK 1–22. 🚀 *Udgivelsespunkt 3 (efter dit ok).*
