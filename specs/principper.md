# Principper for Klar

Faste rammer for al videre udvikling. Alle specs, planer og opgaver skal overholde dem.

## Sprog
- Al tekst i appen er på dansk.
- Kode, kommentarer og commit-beskeder skrives på dansk, hvor det er naturligt.

## Stack
- Appen er én `index.html` med indlejret CSS og JavaScript. Den har intet byggetrin og ingen frameworks.
- Følgende ligger som separate filer ved siden af: `manifest.webmanifest`, `sw.js` (offline) og ikoner.
- Appen hostes med GitHub Pages fra `main` (rodmappen). Repositoryet `soerensigfusson/Klar` er den eneste kilde.

## Kodestil
- JavaScript skrives i strict mode og samlet i én funktion, så intet lægges på `window`.
- Brugerdata og ord indsættes med `textContent`, aldrig med `innerHTML`.
- Farver og afstande samles som CSS-variabler. Lyst og mørkt tema følger telefonens indstilling.
- Designet er skandinavisk minimalt: sandfarvet baggrund, koksgrå tekst og én støvet blå accent. Overskrifter sættes i Space Grotesk og brødtekst i Inter.

## Test
- Hvert acceptkriterie dækkes af en automatisk browsertest (Playwright) i `tests/` eller af et tjek, der er beskrevet i planen.
- Testene køres lokalt mod `index.html` før hver udgivelse.
- Testene er kun til udvikling, og appen må aldrig være afhængig af dem.

## Afhængigheder
- **Tilladt:** Google Fonts (Inter, Space Grotesk) med systemskrift som reserve.
- **Tilladt kun til udvikling:** Playwright.
- **Forbudt:** biblioteker, der køres i appen, analyse, sporing, reklamer, login og eksterne API'er.

## Ikke-funktionelle krav
- **Virker offline:** efter første besøg skal hele appen kunne bruges uden netforbindelse.
- **Egnet til børn:**
  - ingen reklamer, ingen links ud af appen og ingen indsamling af data
  - korte, letlæselige tekster
  - venlig tone uden skæld ud
  - intet tidspres for børneprofiler
- **Data:** fremgang gemmes kun på enheden. En opdatering må aldrig slette eller ødelægge gemt fremgang.
- **Enheder:** appen skal virke på iPhone (Safari) og Android (Chrome) fra 360 px bredde. Trykflader skal være mindst 44 px. Undtagelse (godkendt 16.12.2026): felter i gitre på 8×8 og derover må være ned til 30 px. Tastaturer og knapper holder altid 44 px.

## Udgivelse
- Cache-navnet i `sw.js` tælles op ved hver udgivelse, så telefonerne henter den nye version.
