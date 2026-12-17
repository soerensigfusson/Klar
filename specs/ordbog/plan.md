# Plan: Indbygget ordbog

Status: **Godkendt 17.12.2026**

Bygger på `spec.md` (godkendt 17.12.2026) og `../principper.md`. AK = acceptkriterie i `spec.md`.

## Kilde
- **Ordbog:** Stavekontrolden 2.8.034 (Foreningen for frit tilgængelige sprogværktøjer, baseret på data fra Det Danske Sprog- og Litteraturselskab).
- **Licens:** GPL-2.0, LGPL-2.1 eller MPL-1.1, efter eget valg.
- **Hentes fra:** Hunspell-udgaven i `github.com/wooorm/dictionaries` (`dictionaries/da`).
- **Format:** grundord med bøjningsregler (`index.dic` og `index.aff`) og ca. 170.000 opslag.

## Arkitektur og designvalg

### 1. Ordbogen bygges på forhånd, ikke i appen
Et Python-script, `tools/byg_ordbog.py`, kun til udvikling, læser Hunspell-filerne og bøjer alle grundord ud. Det sker på to måder:

- efter de regelmæssige bøjningsregler, fx huse, katte, lyst, lærte og købt
- ud fra ordbogens liste over uregelmæssige former (`al:`-felterne), fx gik, fik, gav, kom, sad, sov, drak og stod Det skriver derefter to små datablokke direkte ind i `index.html`:

- `ORDBOG3` og `ORDBOG4`: alle godkendte ord på 3 og 4 bogstaver, ca. 1.300 + 3.900 ord, i alt ca. 26 KB (AK 1, 11). Det tal er før filtreringen af forkortelser.
- `ANAGRAM_EKSTRA`: for hvert ord, Anagram kan stille, de andre ord i ordbogen med præcis de samme bogstaver. Det er formentlig kun nogle få hundrede ord (AK 8).

**Fravalgt:**
- At lade appen bøje ordene selv ud fra Hunspell-filerne. Det er 3,8 MB, langsomt at starte og kræver en Hunspell-motor i JavaScript, hvilket principperne forbyder.
- En separat datafil. Principperne siger én `index.html`, og 25 KB passer fint i den (AK 10, 11).

### 2. Filtrering (AK 3, 4)
Scriptet sorterer disse fra:

- **Egennavne:** grundord med stort begyndelsesbogstav, eller som er mærket som proprium (flag 9 og 54).
- **Forkortelser:**
  - grundord med apostrof-bøjning (flag 50, 51, 75 og 76, fx "dvd'en" og "abc'en")
  - grundord, hvis eneste mærke er "sammensætning med bindestreg" (flag 37, fx "atp" og "cpr")
  - ord uden vokal
- **Tegn:** ord med andet end a–å, fx bindestreg, punktum og apostrof.
- **Andet:** former, der kun må bruges inde i sammensatte ord, eller som er mærket ulovlige (flag 36 og 6).

Ordbogen rummer også ord uden bøjningsmærker, og blandt dem gemmer sig enkelte forkortelser som "atm" og "avs". Jeg gennemgår de 3- og 4-bogstavsord, der er tilbage i den gruppe, i hånden og fører dem, der skal ud, op i en lille fast udelukkelsesliste i scriptet.

Grove ord og bandeord beholdes (AK 4).

### 3. Godkendelse i appen
- `gyldigtSkridt(fra, til, who)` slår ordet op i `ORDBOG3`/`ORDBOG4` og i den godkendte ordkædeliste, hvis et listeord skulle mangle i ordbogen (AK 1, 2). Kravet om 3 bogstaver for børn er uændret.
- `anagramOk(w, g)` godkender også `g`, hvis det står i `ANAGRAM_EKSTRA` for `w` (AK 8, 9).
- Opgavegenerering og "Vis svar" bruger fortsat kun de godkendte lister (AK 6).

### 4. Licens (AK 12)
- `ORDBOG-LICENS.md` med kilde, version, ophavsret, de tre licenser og en henvisning til den oprindelige ordbog. Ordbogsdataene i appen udgives under MPL-1.1.
- Et afsnit i README.

## Datamodel og grænseflader
Lagret fremgang er uændret.

```
var ORDBOG3 = '...'.split(' ');           // sorteret, små bogstaver i kilden, store i appen
var ORDBOG4 = '...'.split(' ');
var ANAGRAM_EKSTRA = { 'SLOT': ['LOTS', ...], ... };

erOrdbogsord(ord) → bool                   // nyt, også i __klarTest
gyldigtSkridt(fra, til, who) → bool        // bruger nu ordbogen
anagramOk(w, g) → bool                     // bruger nu ANAGRAM_EKSTRA
```

## Filer

| Fil | Ændring |
|---|---|
| `tools/byg_ordbog.py` | Nyt: henter, bøjer, filtrerer og skriver datablokkene ind i `index.html` mellem faste markører |
| `index.html` | Datablokke, `erOrdbogsord`, nye `gyldigtSkridt` og `anagramOk` |
| `ORDBOG-LICENS.md` | Ny |
| `README.md` | Afsnit om ordbogen og hvordan den genbygges |
| `sw.js` | Cache-navnet tælles op til `klar-v9` |
| `tests/test_ordbog.py` | Nye tests |
| `tests/test_v2_ordkaede.py` | Testen, der kræver afvisning af et ukendt ord, opdateres til at bruge et ord, der hverken findes i ordbogen eller på listen |

## Teststrategi

| AK | Bevis |
|---|---|
| 1 | `gyldigtSkridt` godkender bl.a. HUSE, KATS og LYSE (regelmæssige bøjninger) og GIK, FIK, GAV, KOM, SOV, DRAK og STOD (uregelmæssig datid) for alle spillertyper; en kæde gennem et ord, der kun står i ordbogen, kan spilles på skærmen |
| 2 | Alle 505 listeord godkendes af `erOrdbogsord` eller listen |
| 3 | En fast prøveliste af egennavne og forkortelser (fx AASE, ATP, GPS, DVD, CPR, BMX, TORS, XII) afvises; ingen ord i ordbogen er uden vokal |
| 4 | Et par almindelige grove ord fra kilden findes i ordbogen |
| 5 | Et opdigtet ord (fx QXZ eller ØØØØ) afvises med beskeden, og runden fortsætter |
| 6 | 300 opgaver pr. niveau: start, slut og "Vis svar"-kæden står kun på den godkendte liste (børnelisten for børn) |
| 7 | En kæde gennem et ordbogsord, der ikke er på listen, giver "Rigtigt." |
| 8 | Et puslespil med et kendt alternativ (fx SLOT → LOTS, eller et alternativ, scriptet har fundet) godkendes; et ikke-ord med samme bogstaver afvises |
| 9 | Grundlagets anagramtests består uændret |
| 10 | Offline-testen spiller en ordkæde med et ordbogsord |
| 11 | `index.html` er højst 150 KB større end i udgivelse 3 (`62e2d45`); forsiden bliver synlig inden for samme tidsramme som før |
| 12 | `ORDBOG-LICENS.md` findes og nævner Stavekontrolden og MPL-1.1; README linker til den |

## Risici
- **Forkortelser slipper igennem.** Filteret er en tommelfingerregel. *Afbødning:* gennemgang i hånden af de ord uden mærker, der er tilbage, plus udelukkelseslisten. Et par overså forkortelser er harmløse, fordi de kun godkendes, aldrig vises.
- **Engelske og sjældne ord godkendes,** fx "web" og "boy". Det er et bevidst valg af en bred ordbog (spec'en).
- **Licens.** Ordbogen er fri, men kræver kildeangivelse og licensfil, og repositoryet er offentligt. Jeg er ikke jurist; MPL-1.1 med licensfil og henvisning til kilden er den gængse måde at gøre det på.
- **Byggescriptet kræver adgang til GitHub,** men kun når ordbogen skal genbygges, ikke når appen bruges.
