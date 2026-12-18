# Plan: Tydeligere succes

Status: **Godkendt 18.12.2026**

Bygger på `spec.md` (godkendt 18.12.2026), `../principper.md` og prototypen ("Klar succes-prototype"). AK = acceptkriterie i `spec.md`.

## Arkitektur og designvalg

### 1. Ét fælles sted for rundesucces (AK 1–5)
Alle 11 øvelser afslutter allerede en runde med `videre(ok)`. Den udvides til `videre(ok, element)`:

- **Rigtigt svar:**
  - et overlay med ✓ i en cirkel og "Rigtigt!" lægges over øvelsen
  - `element` (det løste felt, ordet eller gitteret) får klassen `.pop`
  - lyd og vibration afspilles
  - næste runde startes med `later(…, AUTO_MS)`, hvor `AUTO_MS` = 1200
  - ingen "Videre"-knap
- **Forkert svar:** uændret (AK 3).

Lukkes øvelsen, ugyldiggør `later` den ventende overgang, fordi `token` tælles op. Det giver AK 4 uden ny kode.

Rundefunktionerne skal kun give det rigtige element med, når de kalder `videre`. Deres egne beskeder ("Rigtigt." osv.) bevares.

**Fravalgt:** at lægge effekten ind i hver øvelse for sig. Det giver 11 kopier og risiko for, at én bliver glemt.

### 2. Resultatskærm (AK 6–8)
`finish()` bygger tallet ind i en SVG-ring, som i prototypen:

- **Optælling:** tallet tælles op med `requestAnimationFrame` på 900 ms.
- **Ring:** ringen tegnes med `stroke-dashoffset`.
- **Niveau op:** stiger niveauet, glider mærket "Niveau op! x → y" ind efter 950 ms.
- **Konfetti:** en fejlfri øvelse giver konfetti på et `<canvas>` med `pointer-events:none` i 2 sekunder. Farverne er appens egne (accent, blæk, streg og den lyseblå tone).

### 3. "Dagens træning er klaret" (AK 9–10)
- Ny visning, `#v-dag`, i samme stil som Fremgang, med optælling af dage i træk og ugeoversigten (dagens prik fyldes ud). Den genbruger beregningen fra `renderFremgang`.
- Når `finish()` registrerer, at alle tre øvelser i `dagens()` nu er gennemført, og `S.days[i dag].fejret` ikke er sat, fører begge knapper på resultatskærmen til `#v-dag` i stedet. Teksten på den primære knap bliver "Fortsæt".
- `fejret` gemmes, når skærmen vises.

### 4. Lyd (AK 11–13)
Lyden laves med Web Audio som korte sinustoner, uden lydfiler:

- **Rigtigt svar:** to toner.
- **Niveau op:** fire toner.
- **Dagens træning:** seks toner.

Telefoner, især iPhone, tillader kun lyd efter et tryk. Lydmotoren startes derfor ved første tryk i appen (`pointerdown`, én gang), så senere lyde, fx efter den automatiske overgang, også kan spilles. Alle kald er pakket ind, så en blokeret lyd aldrig giver fejl.

Indstillingen gemmes som `S.lyd`. Er den ikke sat, er den til for børn og fra for voksne (AK 12). Fremgang får en kontakt "Lyd" med `role="switch"`, under knappen "Skift spiller".

### 5. Vibration (AK 5)
`navigator.vibrate(35)`, hvis funktionen findes, i en `try`.

### 6. Reduceret bevægelse (AK 14)
- Den globale CSS-regel slår allerede alle animationer fra.
- Scriptet tjekker desuden `matchMedia('(prefers-reduced-motion: reduce)')` og springer optællingen og konfettien over.
- Den automatiske overgang og lyden er uændrede.

### 7. Ur (AK 15)
`tastRound` stopper allerede uret, når der er svaret (`done`). Der ændres intet.

## Datamodel
Samme nøgle `klar.v1`. Begge nye felter er valgfrie, så gammel fremgang indlæses uændret:

- `S.lyd`: `true`, `false` eller ikke sat
- `S.days["ÅÅÅÅ-MM-DD"].fejret`: `true` eller ikke sat

**Testadgang (kun med `?test`):** `__klarTest.tempo(ms)` ændrer `AUTO_MS`, og `__klarTest.lydLog()` returnerer de lyde, der er bedt om, så testene kan se lyden uden at høre den.

## Filer

| Fil | Ændring |
|---|---|
| `index.html` | `videre`, `finish`, overlay, resultatring, konfetti, `#v-dag`, lydmotor, lydkontakt, testadgang |
| `sw.js` | Cache-navnet tælles op til `klar-v11` |
| `tests/conftest.py` | `aaben` sætter `tempo(150)`, så suiten ikke bliver langsom; `svar_runde` venter på næste runde i stedet for at trykke "Videre" ved rigtigt svar |
| De eksisterende tests, der trykker "Videre" efter rigtigt svar | Tilpasses (11 steder) |
| `tests/test_succes.py` | Nye tests |

## Teststrategi

| AK | Bevis |
|---|---|
| 1 | I alle 11 øvelser: rigtigt svar giver synligt overlay med "Rigtigt!" og `.pop` på et element |
| 2 | Med styret ur (`clock.install`, tempo 1200): ingen "Videre"-knap, og næste runde efter 1,2 s, men ikke efter 1,0 s |
| 3 | Forkert svar, udløbet tid og "Vis svar" viser stadig "Videre", og ingen overlay |
| 4 | Lukning inden 1,2 s: forsiden bliver stående, og intet gemmes |
| 5 | `navigator.vibrate` erstattes af en optæller: kaldet én gang med højst 40 ms; uden `vibrate` ingen fejl |
| 6 | Tallet starter på 0 og ender på resultatet; ringens andel svarer til rigtige ÷ runder |
| 7 | "Niveau op!" med det rigtige niveau vises kun, når niveauet stiger |
| 8 | Fejlfri øvelse: et `<canvas>` med `pointer-events:none`, der er væk efter 2,5 s; ingen konfetti ved fejl |
| 9 | Med dagens tre øvelser spillet igennem: resultatskærmen fører til "Dagens træning er klaret" med dage i træk og dagens prik udfyldt |
| 10 | En fjerde øvelse samme dag viser den ikke; `fejret` er gemt |
| 11 | `lydLog` har "rigtig", "niveau" og "dag" de rigtige steder |
| 12 | Standard: til for børn, fra for voksne; kontakten skifter og overlever genindlæsning |
| 13 | Uden Web Audio (fjernet i testen) virker alt uden fejl; ingen lydfiler hentes |
| 14 | Med reduceret bevægelse: ingen konfetti, tallet står straks på resultatet, og overgangen sker stadig |
| 15 | Hovedregning: efter rigtigt svar står urets bjælke stille |
| 16 | Lyst og mørkt tema på overlay og de nye skærme; trykflader på 360 px; offline-testen dækker den nye visning |

**Manuelt tjek på telefonen:** lyd og vibration kan ikke høres eller mærkes i testene.

## Risici
- **Lyd på iPhone.** Lyd kræver første tryk, og lydløs-knappen slår den fra. *Afbødning:* opstart ved første tryk; uden lyd virker resten (AK 13).
- **Automatisk videre kan føles for hurtigt.** *Afbødning:* `AUTO_MS` er én konstant og let at justere efter din afprøvning.
- **Ændringen i `videre` rører alle øvelser.** *Afbødning:* hele suiten, inklusive de 11 gennemspilninger, skal bestå tre gange.
