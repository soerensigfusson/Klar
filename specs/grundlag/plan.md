# Plan: Klar – grundlag

Status: **Godkendt 16.12.2026**

Bygger på `spec.md` (godkendt 16.12.2026) og `../principper.md`. Numrene (AK 1–33) henviser til acceptkriterierne i spec'en.

Appen findes allerede og opfylder næsten hele spec'en. Planen dækker derfor to ting:

1. **Én ændring i appen:** en egen mellemliste af ord til barn 10–12 år (AK 21).
2. **Testgrundlag:** automatiske tests, der beviser alle 33 acceptkriterier, så version 2 kan bygges uden at ødelægge noget.

## Arkitektur og designvalg

### 1. Appen forbliver én fil
`index.html` beholder sin opdeling i ét script: lagring, visninger, session og øvelser. Ingen omstrukturering ud over det, testene kræver.

- **Fravalgt:** at dele koden op i moduler nu. Det strider mod principperne og giver ingen gevinst for brugeren.

### 2. Repositoryet er den eneste kilde
`index.html` i repositoryet redigeres direkte. Den kopi af appen, der ligger som Claude-side, opdateres ikke længere.

- **Fravalgt:** at blive ved med at bygge repositoryets fil ud fra Claude-kopien. Det giver to kilder og risiko for afvigelser.

### 3. Testadgang via `?test`
Åbnes appen med `?test` i adressen, gør scriptet en lille samling af interne funktioner tilgængelig som `window.__klarTest`:

- ordvalg og ordlister
- generatorer til talrækker, hovedregning og sudoku
- niveauberegningen

Uden `?test` lægges intet på `window`, som principperne kræver.

- **Begrundelse:** flere kriterier gælder for alle tilfældige opgaver (AK 19, 21–24), fx at hver sudoku har præcis én løsning. Det kræver hundredvis af stikprøver, hvilket er for langsomt og ustabilt via klik.
- **Fravalgt:** kun at teste via skærmen. Det går til kriterier, der handler om brugerflow, men ikke til egenskaber ved generatorerne.

### 4. Forudsigelige tests
Hver test kører med:

- **fast dato og tid**, via Playwrights ur-styring (`page.clock`)
- **fast tilfældighed**, ved at `Math.random` erstattes af en version med fast startværdi, før appen indlæses

Så giver samme test altid samme opgaver.

### 5. Mellemliste til barn 10–12 år (AK 21)
- Ny ordliste `ORD_MELLEM` med ca. 60 almindelige ord på 5–8 bogstaver i 6 kategorier, fx Natur, Dyr, Mad, Skole, Sport og Rejse.
- Barn 10–12 år får `ORD_BARN` + `ORD_MELLEM`, aldrig `ORD`.
- Godkendelse af alternative anagrammer tjekker alle tre lister.
- Ordlængderne pr. niveau (`LEN.stor`) er uændrede.

## Datamodel og grænseflader

**Lagring (uændret):** nøglen `klar.v1` i browserens lokale lager.

```
{ levels:  { <øvelse>: niveau },
  days:    { "ÅÅÅÅ-MM-DD": { done: [<øvelse>], secs: sekunder } },
  profile: { who: "voksen"|"stor"|"lille", start: "let"|"mellem"|"svaer" } }
```

**Testadgang (kun med `?test`):**

```
window.__klarTest = {
  ordliste(who) → [{w, k}],         // ordene en spillertype kan få
  vaelgOrd(who, niveau) → {w, k},
  talraekke(who, niveau) → [tal],   // en række, sidste tal er svaret
  regnestykke(who, niveau) → [tekst, resultat, distraktorer],
  sudoku(N, givne) → {sol, puz},
  antalLoesninger(puz, N) → tal,
  nytNiveau(gammelt, rigtige, runder, max, erBarn) → tal,
  startNiveau(max, start, erBarn) → tal
}
```

## Filer

| Fil | Ændring |
|---|---|
| `index.html` | `ORD_MELLEM`, ordvalg for 10–12 år og testadgang bag `?test` |
| `sw.js` | Cache-navnet tælles op til `klar-v5` |
| `tests/conftest.py` | Fælles opsætning: lokal webserver, fast tid, fast tilfældighed og hjælpere til at klikke en øvelse igennem |
| `tests/test_start.py` | AK 1–4 |
| `tests/test_forside.py` | AK 5–9 |
| `tests/test_oevelse_faelles.py` | AK 10–16 |
| `tests/test_hukommelse.py` | AK 17–18 |
| `tests/test_ord.py` | AK 19–21 |
| `tests/test_tal.py` | AK 22–23 |
| `tests/test_gitter.py` | AK 24 |
| `tests/test_fremgang.py` | AK 25–27 |
| `tests/test_lagring_pwa.py` | AK 28–33 |
| `requirements-dev.txt` | `pytest`, `playwright` |
| `README.md` | Afsnit om at køre testene |

## Teststrategi

Testene skrives i Python med pytest og Playwright. De kører i en telefonstørrelse (390×844) mod en lokal webserver, fordi offline-delen kræver http.

| AK | Bevis |
|---|---|
| 1 | Ny browser: startskærmen vises, og Voksen og Mellem er valgt |
| 2 | `startNiveau` for alle kombinationer, og niveauerne efter "Kom i gang" stemmer i lageret |
| 3 | Lager med gamle niveauer uden spiller: valg af Let sænker intet |
| 4 | "Skift spiller" viser de nuværende valg, og Let sætter alle niveauer til 1 |
| 5 | Fast tid 20:30 giver "God aften." og den rigtige dato |
| 6 | Dagens forslag har tre forskellige områder og er ens to gange samme dag; en anden dato giver et andet forslag |
| 7–8 | Én gennemført øvelse giver ✓ og "Fortsæt …"; tre giver "Klaret i dag …"; knappen starter den første ikke-gennemførte |
| 9 | Biblioteket har 7 knapper i 4 grupper, og hver starter sin øvelse |
| 10 | Tælleren viser "1 af N" for alle øvelser og spillertyper |
| 11 | Lukning midt i en øvelse gemmer intet |
| 12–13 | Et forkert svar viser det rigtige; "Vis svar" tæller som forkert |
| 14 | Resultatskærmen har alle felter, og knapperne fører det rigtige sted hen |
| 15 | `nytNiveau` for 100, 80, 50 og 40 % for voksen og barn, inklusive grænserne 1 og max |
| 16 | Dagens dato får øvelsen og sekunderne |
| 17 | Gitterstørrelse og antal felter pr. niveau; "Tjek" kan først bruges ved det rigtige antal; længere visning for børn |
| 18 | Ingen gentagelser lige efter hinanden (500 stikprøver); et forkert tryk afslutter runden |
| 19 | Bogstaverne står aldrig i rigtig rækkefølge; et alternativt anagram godkendes; et bogstav kan fjernes |
| 20 | De manglende bogstaver og snydebogstaverne er korrekte (500 stikprøver) |
| 21 | Ordlisterne pr. spillertype: 10–12 år får aldrig voksenord; ingen gentagelse inden for en øvelse |
| 22–23 | Fire forskellige svar, heraf ét rigtigt; aldrig negative tal; ingen samme type to gange i træk (1000 stikprøver pr. niveau og spillertype) |
| 24 | `antalLoesninger` = 1 for 200 gitre pr. niveau; tastatur og fejlmarkering |
| 25–26 | Konstrueret historik giver det forventede antal dage i træk, uge og minutter |
| 27 | Plus og minus ændrer niveauet og kan ikke bruges ved grænserne |
| 28 | Fremgang overlever genindlæsning |
| 29 | Lager i det gamle format (uden spiller) indlæses uden fejl |
| 30 | Manifestet har navn, ikoner, fuld skærm og start-adresse. **Manuelt tjek:** føj til hjemmeskærmen på din telefon |
| 31 | Efter første besøg kan appen genindlæses offline, og alle øvelser kan startes |
| 32 | En ny version af `sw.js` med nyt cache-navn bruges ved anden indlæsning |
| 33 | Mørkt tema giver mørk baggrund og lyst tema lys |

## Risici
- **Ustabile tests:** tilfældige data og tid kan give tests, der sommetider fejler. *Afbødning:* fast tid og fast tilfældighed i alle tests.
- **Testadgangen kan slå igennem i drift:** *Afbødning:* en test bekræfter, at `window.__klarTest` ikke findes uden `?test`.
- **Mellemlistens kvalitet:** ordene er mine forslag. *Afbødning:* listen gennemgås af dig, før opgaven afsluttes.
- **Offline-testen afhænger af browserens offline-funktion:** den kan opføre sig anderledes end Safari på iPhone. *Afbødning:* et manuelt tjek på telefonen ved udgivelse (sammen med AK 30).
- **Rettelser i koden:** hvis testene finder steder, hvor appen ikke opfylder spec'en, stopper jeg og beskriver afvigelsen, før jeg retter, som arbejdsgangen kræver.
