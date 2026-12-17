# Klar

En lille dansk brain trainer til telefonen: korte daglige øvelser i hukommelse, ord, tal og logik.

**Øvelser (11):** Mønster, Rækkefølge og Rumlig rotation (hukommelse) · Anagram, Find ordet og Ordkæde (ord) · Talrækker, Hovedregning og Talgåde (tal) · Logisk gitter og Nonogram (logik).

Krav, planer og opgaver ligger i `specs/`.

Appen er én statisk side (`index.html`) med manifest og service worker, så den kan føjes til hjemmeskærmen og bruges offline. Fremgang gemmes kun lokalt i browseren.

Hostes med GitHub Pages fra `main` (rodmappen).

## Tests

Appen har automatiske browsertests, der dækker acceptkriterierne i `specs/`.

```
pip install -r requirements-dev.txt
python -m playwright install chromium
pytest tests
```

Testene starter selv en lokal webserver og kører appen i telefonstørrelse med fast dato og fast tilfældighed. Åbnes appen med `?test` i adressen, gør den sine interne funktioner tilgængelige for testene; uden `?test` lægges intet frem.

Husk at tælle cache-navnet i `sw.js` op ved hver udgivelse.

## Ordbog

Ordkæde og Anagram godkender ord fra en indbygget dansk ordbog, udtrukket af Stavekontrolden (MPL 1.1). Se `ORDBOG-LICENS.md` for kilde og licens.

Ordbogen ligger direkte i `index.html` og virker offline. Den genbygges med:

```
python tools/byg_ordbog.py
```

Scriptet henter ordbogen fra GitHub, bøjer ordene ud, sorterer egennavne og forkortelser fra og skriver resultatet ind i `index.html`.
