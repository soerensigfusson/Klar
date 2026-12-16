# Plan: Klar – version 2

Status: **Godkendt 16.12.2026**

Bygger på `spec.md` (godkendt 16.12.2026), `../principper.md` og den eksisterende kode og testopsætning fra grundlaget. AK = acceptkriterie i version 2's spec. G-AK = acceptkriterie i grundlagets spec.

## Afgjort afvigelse
**Trykflader i store gitre** (godkendt 16.12.2026):

- Felter i gitre på 8×8 og derover (9×9-sudoku, nonogram på 8×8 og 9×9 – se også ændringen i spec AK 20) må være ned til 30 px.
- Tastaturer og knapper holder altid mindst 44 px.
- Valgte felter markeres tydeligt.
- AK 21 og principperne er opdateret tilsvarende.

## Arkitektur og designvalg

Appen forbliver én `index.html`. Hver ny øvelse følger samme mønster som de eksisterende:

- en ren generator, som testene kan kalde via `?test`
- en rundefunktion i `ROUND`, der bygger skærmen og bruger de fælles funktioner `videre`, `finish` og niveaureglen

### A. Ur og tastesvar i hovedregning (AK 1–6)
- For voksne bruger `ROUND.hoved` et nyt taltastatur (0–9, slet og OK) i stedet for `choiceRound`. Børn beholder svarmulighederne uændret (AK 6).
- `hovedTid(niveau)` giver tidsgrænsen efter tabellen i AK 3.
- Nedtællingen vises som en bjælke, der krymper. Tiden måles med `Date.now()` og tjekkes hvert 100. millisekund via den eksisterende `later` (som stoppes, hvis øvelsen lukkes).
- Når tiden er gået, låses tastaturet, og det rigtige svar vises (AK 4).
- **Fravalgt:** CSS-animation alene. Den kan ikke afgøre, hvornår tiden er gået, og er svær at teste.

### B. 9×9-sudoku (AK 7–11)
- `gitterParams` udvides med niveau 9–12: N=9, bokse på 3×3 og 36, 32, 28 og 25 givne tal. Voksnes højeste niveau bliver 12, børns forbliver 8.
- `runder(id)` bliver `runder(id, niveau)`, så Logisk gitter har 1 runde på niveau 9–12 (AK 8).
- Sudoku-løseren omskrives med bitmasker og "felt med færrest muligheder først". Den nuværende naive løser er for langsom til at tjekke entydighed i 9×9.
- Fremhævning af samme tal (AK 10): klassen `.same` sættes på felter med samme værdi som det valgte felt, kun når N=9.
- Tastaturet (AK 11) får to rækker: 1–5 og 6–9 + slet.
- **Fravalgt:** at generere gitre i en Web Worker. Det er mere kode, og en hurtig løser er nok. Risikoen er beskrevet nedenfor.

### C. Diskret påmindelse (AK 12–14)
- Nyt element under hilsenen på forsiden, udfyldt i `renderHjem`. Teksten kommer fra `paamindelse(dage)`, der bruger samme optælling af dage i træk som Fremgang, men kun til og med i går.
- Elementet bruger samme dæmpede farve som anden hjælpetekst.

### D. Nye øvelser (AK 15–20)
Øvelserne `rotation`, `ordkaede`, `talgaade` og `nonogram` tilføjes til `GAMES` og `KMAX`. Desuden opdateres `AREAS`, så de fire områder har 3, 3, 3 og 2 øvelser, og biblioteket får de nye knapper med egne ikoner.

**Rumlig rotation (AK 17)**
- Figurer genereres som tilfældige sammenhængende felter: 4 felter på niveau 1, stigende til 9 for voksne og 7 for børn.
- Figurer beskrives ved deres "normalform", så drejninger og spejlinger kan sammenlignes.
- **Voksne:** fra niveau 3 vælges kun figurer, hvis spejling ikke kan drejes over i figuren selv. Så er spejlingen garanteret et forkert svar.
- **Børn:** de forkerte svar er andre figurer af samme størrelse, som ikke kan drejes over i den rigtige.
- **Voksne fra niveau 5:** figuren vises i 2,5 sekunder og skjules, før svarmulighederne vises.

**Ordkæde (AK 18)**
- Ny ordliste med ca. 350 almindelige danske ord på 3 og 4 bogstaver, heraf en børnevenlig delmængde med 3-bogstavsord.
- Ved opstart bygges en graf, hvor to ord er forbundet, hvis de afviger med præcis ét bogstav.
- En opgave vælges ved at finde et slutord i præcis den afstand, niveauet kræver (bredde-først søgning):
  - voksne: 2, 2, 3, 3, 4, 5 skridt, med 4-bogstavsord fra niveau 3
  - børn: 2, 2, 3, 3 skridt
- Spilleren trykker på et bogstav i det seneste ord og vælger et nyt bogstav på et dansk bogstavtastatur.
- Ugyldige ord afvises med en venlig besked uden fejl.
- Kæden er løst, når slutordet nås. "Vis svar" viser en korteste kæde.

**Talgåde (AK 19)**
- Opgaver genereres ved at trække tal og prøve alle kombinationer (højst 4 tal, så det er hurtigt), med de regnearter spillertypen må bruge.
- Måltallet vælges blandt de resultater, der kun kan nås ved at bruge alle tallene, inden for spillertypens grænser.
- Spilleren trykker tal, regneart og tal, og resultatet erstatter de to tal. Fortryd går ét trin tilbage.
- Er der ét tal tilbage, og det ikke er måltallet, vises "Ikke målet – fortryd og prøv igen" uden at det tæller som fejl. "Vis svar" viser en løsning trin for trin.
- Niveauerne hæver måltallets størrelse og talområdet.

**Nonogram (AK 20)**
- **Voksne:** tilfældige mønstre med ca. 55 % farvede felter. De bruges kun, hvis en linjeløser kan løse dem fuldt ud, hvilket garanterer præcis én løsning, der kan findes med logik.
- **Børn:** et håndlavet bibliotek med ca. 12 figurer på 4×4 og 12 på 5×5, fx hjerte, hus, træ, stjerne, båd og kat. Alle tjekkes af den samme linjeløser i testene. Figurens navn vises, når den er løst.
- Et tryk skifter mellem farvet, × og tomt. Opgaven tjekkes automatisk, hver gang et felt ændres.

### E. Fælles (AK 15, 16, 21, 22)
- Ved indlæsning får nye øvelser uden gemt niveau `startNiveau` ud fra spillerens gemte valg (AK 22). Eksisterende data røres ikke.
- Grundlagets tests, der antager 7 øvelser (G-AK 9, 10 og 27), opdateres til 11, fordi version 2 ændrer G-AK 9.

## Datamodel og grænseflader

**Lager:** samme nøgle og format. Nye nøgler i `levels`: `rotation`, `ordkaede`, `talgaade` og `nonogram`. Intet fjernes.

**Testadgang (`window.__klarTest`, kun med `?test`):**

```
hovedTid(niveau) → sekunder
gitterParams(niveau) → {N, bh, bw, giv}          // nu også 9–12
paamindelse(dageObj, iDag) → tekst | ""
figur(størrelse, kræverSpejlForskel) → felter
rotationOpgave(who, niveau) → {figur, valg:[4], rigtig, skjul}
kanDrejesTil(a, b) → bool
ordkaedeOrd(who) → [ord]
ordkaedeOpgave(who, niveau) → {start, slut, kæde}
gyldigtSkridt(fra, til, who) → bool
talgaadeOpgave(who, niveau) → {tal, maal, regnearter, løsning}
talgaadeKanNaas(tal, maal, regnearter) → bool
nonogramOpgave(who, niveau) → {N, løsning, rækker, kolonner, navn?}
linjeLoes(rækker, kolonner, N) → løsning | null
```

## Filer

| Fil | Ændring |
|---|---|
| `index.html` | Alt ovenfor, inklusive ordkædelisten og nonogramfigurerne |
| `sw.js` | Cache-navnet tælles op til `klar-v6` |
| `tests/conftest.py` | `svar_runde` udvides til de nye øvelser og tastesvar; hjælper til uret (`page.clock.install`) |
| `tests/test_forside.py`, `test_oevelse_faelles.py`, `test_fremgang.py`, `test_start.py` | 7 → 11 øvelser |
| `tests/test_v2_hoved.py` | AK 1–6 |
| `tests/test_v2_sudoku9.py` | AK 7–11 |
| `tests/test_v2_paamindelse.py` | AK 12–14 |
| `tests/test_v2_rotation.py` | AK 17 |
| `tests/test_v2_ordkaede.py` | AK 18 |
| `tests/test_v2_talgaade.py` | AK 19 |
| `tests/test_v2_nonogram.py` | AK 20 |
| `tests/test_v2_faelles.py` | AK 15, 16, 21, 22 |

## Teststrategi

| AK | Bevis |
|---|---|
| 1–2 | Voksen: tastatur 0–9, slet og OK; OK er låst uden input. Barn: fire svarknapper |
| 3 | `hovedTid` for niveau 1–10 |
| 4 | Uret styres med `page.clock.install`: efter tidsgrænsen + 0,1 s er tastaturet låst, det rigtige svar vises, og runden tæller forkert |
| 5 | Forkert tastet svar viser det rigtige og tæller forkert; rigtigt svar giver "Rigtigt." |
| 6 | Børn har intet ur og ingen tastatur i hovedregning |
| 7 | Voksnes højeste niveau er 12 og børns 8; `gitterParams(9–12)` |
| 8 | "1 af 1" på niveau 9–12 |
| 9 | 50 gitre pr. niveau 9–12 har præcis én løsning og det rigtige antal givne tal; hvert gitter genereres på under 1 sekund |
| 10 | Valg af et felt med tallet 5 giver `.same` på alle 5-felter i 9×9, men ikke i 6×6 |
| 11 | Ti taster, hver mindst 44×44 px |
| 12–14 | `paamindelse` for 0, 1, 2 og 5 dage i træk; påmindelsen vises og skjules på forsiden; farven er den dæmpede tekstfarve |
| 15 | 11 knapper i 4 grupper; dagens forslag har tre forskellige områder over 30 dage og bruger alle 11 øvelser |
| 16 | Alle 11 øvelser kan spilles igennem med rigtige og forkerte svar for alle spillertyper; resultat og niveau opdateres |
| 17 | 300 opgaver pr. niveau og spillertype: præcis ét svar kan drejes over i figuren; voksne fra niveau 3 har spejlinger som forkerte svar; børn aldrig; skjulning fra niveau 5 kun for voksne |
| 18 | Alle 300 opgaver pr. niveau har en kæde af den rigtige længde; børn kun 3-bogstavsord fra børnelisten; en anden gyldig kæde godkendes; ugyldige ord afvises uden fejl; "Vis svar" viser en gyldig kæde |
| 19 | 300 opgaver pr. niveau og spillertype kan løses med alle tal; regnearter og måltal overholder tabellen; aldrig negative mellemresultater; fortryd og "Ikke målet" virker |
| 20 | Linjeløseren løser alle 200 voksenopgaver pr. niveau og alle børnefigurer entydigt; gitterstørrelser pr. niveau; trykcyklussen; børn ser figurens navn |
| 21 | Offline-testen udvides til de 4 nye øvelser; tema-tjek på de nye skærme; trykflader måles (44 px, dog mindst 30 px for felter i gitre på 8×8 og derover); børn har intet ur nogen steder |
| 22 | Et lager fra grundlaget (7 øvelser) indlæses; de nye øvelser får det rigtige startniveau, og de gamle niveauer er uændrede |

## Risici

- **9×9 på en ældre telefon.** Det kan tage over et sekund at generere et entydigt gitter med 25 givne tal. *Afbødning:* den hurtigere løser og en tidstest. Er den for langsom, stopper jeg og foreslår en Web Worker eller 28 givne tal på niveau 12.
- **Ordkædelistens kvalitet.** Ord, spilleren kender, kan mangle og dermed blive afvist. *Afbødning:* du får listen til gennemsyn. Afviste ord tæller ikke som fejl.
- **Talgåde kan blive for svær eller for let.** Sværhedsgraden følger ikke nødvendigvis måltallets størrelse. *Afbødning:* niveauerne justeres efter dine og pigernes første runder.
- **Filstørrelse.** Ordlisten og figurerne gør `index.html` ca. 15–20 KB større. Det er acceptabelt, også offline.
- **Omfang.** Version 2 er omtrent dobbelt så meget kode som grundlaget. Opgavelisten deles derfor, så hver feature kan udgives for sig.
