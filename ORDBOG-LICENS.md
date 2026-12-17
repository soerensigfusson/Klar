# Ordbog: kilde og licens

Klars indbyggede ordbog (`ORDBOG3`, `ORDBOG4` og `ANAGRAM_EKSTRA` i `index.html`) er udtrukket af:

**Stavekontrolden – Danish dictionary files for Hunspell**
Version 2.8.034 – 01-11-2023
© 2020 Foreningen for frit tilgængelige sprogværktøjer – https://www.stavekontrolden.dk
Baseret på data fra Det Danske Sprog- og Litteraturselskab – https://dsl.dk

Hentet fra Hunspell-udgaven i https://github.com/wooorm/dictionaries (`dictionaries/da`).

Stavekontrolden udgives under følgende open source-licenser, efter eget valg:

- GNU GPL version 2.0 – https://www.gnu.org/licenses/gpl-2.0.html
- GNU LGPL version 2.1 – https://www.gnu.org/licenses/lgpl-2.1.html
- Mozilla MPL version 1.1 – https://www.mozilla.org/en-US/MPL/1.1/

Klar bruger og videregiver ordbogsdataene under **MPL 1.1**. Dataene i `index.html` (mellem markørerne `/*ORDBOG-START*/` og `/*ORDBOG-SLUT*/`) er en bearbejdning: ordene er bøjet ud, egennavne og forkortelser er sorteret fra, og kun ord på 3 og 4 bogstaver samt anagrammer af Klars opgaveord er taget med. Bearbejdningen kan genskabes med `tools/byg_ordbog.py`.

Resten af Klar er ikke omfattet af denne licens.
