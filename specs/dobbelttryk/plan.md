# Plan: Ingen zoom ved dobbelttryk

Status: **Godkendt 18.12.2026**

Bygger på `spec.md` (godkendt 18.12.2026). AK = acceptkriterie i `spec.md`.

## Designvalg

### 1. `touch-action: manipulation` på alle elementer (AK 1, 2, 3, 5)
I den fælles stil i `index.html`: `*{touch-action:manipulation}`.

- Det slår dobbelttryk-zoom fra, men tillader stadig rulning og zoom med to fingre.
- Det fjerner samtidig browserens forsinkelse på ca. 300 ms, mens den venter på et eventuelt dobbelttryk.
- Reglen sættes på alle elementer og ikke kun på `html`, fordi Safari på iPhone ikke altid respekterer den, når den kun står på roden.

**Fravalgt:**
- `user-scalable=no` eller `maximum-scale=1` i viewport. Det ville også blokere zoom med to fingre (AK 3), og Safari ignorerer det alligevel.
- At fange dobbelttryk med JavaScript (`preventDefault` på `touchend`). Det er skrøbeligt og kan sluge rigtige tryk (AK 2).

### 2. Ingen tekstmarkering på trykflader (AK 4)
`button` og spilområdet (`#spil`) får `user-select:none` (også med `-webkit-`-præfiks) og `-webkit-touch-callout:none`. Den øvrige tekst, fx på Fremgang, kan stadig markeres.

### 3. Viewport uændret (AK 3)
`<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` beholdes uden begrænsninger på zoom.

## Filer

| Fil | Ændring |
|---|---|
| `index.html` | To CSS-regler i den fælles stil |
| `sw.js` | Cache-navnet tælles op til `klar-v10` |
| `tests/test_dobbelttryk.py` | Nye tests |

## Teststrategi

Testene kører i Chromium med telefonemulering (berøringsskærm og mobil-viewport).

| AK | Bevis |
|---|---|
| 1 | Beregnet `touch-action` er `manipulation` på `html`, `body`, knapper, felter og baggrund på hver skærm; to hurtige `touchscreen.tap` samme sted efterlader `visualViewport.scale` på 1 |
| 2 | To hurtige tryk på et nonogramfelt giver ×; to hurtige tryk på tasten 1 i hovedregning giver "11" |
| 3 | Viewport-meta indeholder hverken `user-scalable=no` eller `maximum-scale` |
| 4 | Efter to hurtige tryk på en knap er `getSelection()` tom; `user-select` er `none` på knapper og `#spil` |
| 5 | Dækkes af `touch-action: manipulation` (AK 1) |

**Manuelt tjek på din iPhone:** testbrowseren er Chromium. Safaris dobbelttryk-zoom kan ikke testes automatisk her, så det skal tjekkes på telefonen efter udgivelsen.

## Risici
- **Ældre iPhones (før iOS 13)** understøtter ikke `touch-action`. Det er acceptabelt.
- **Zoom med to fingre** kan i sjældne tilfælde lade siden stå forstørret. Det er brugerens eget valg og var også muligt før.
