# Spec: Tydeligere succes

Status: **Godkendt 18.12.2026**

Bygger på `specs/grundlag`, `specs/version-2` og `specs/ordbog`. Deres acceptkriterier gælder fortsat, medmindre denne spec ændrer dem udtrykkeligt.

## Formål
Når spilleren løser en opgave, står der i dag kun en lille tekst ("Rigtigt."). Succes skal føles og ses tydeligt – for en runde, for en hel øvelse og for dagens træning – uden at bryde det rolige, minimale design.

## Brugerhistorier
1. Som spiller vil jeg tydeligt se og mærke, at jeg svarede rigtigt, så det føles godt.
2. Som spiller vil jeg ikke skulle trykke "Videre" efter hvert rigtigt svar.
3. Som spiller vil jeg fejres, når jeg stiger i niveau eller har en fejlfri runde.
4. Som spiller vil jeg have en særlig afslutning, når dagens træning er klaret.
5. Som barn vil jeg høre en glad lyd, når jeg har ret.

## Acceptkriterier

### Rundesucces
1. Givet et rigtigt svar i en hvilken som helst øvelse, så vises inden for 100 ms:
   - et stort ✓ i en cirkel og "Rigtigt!" i accentfarven
   - en kort "pop"-animation af det løste element (fx svarknappen, gitteret eller ordet), højst 600 ms
2. Givet et rigtigt svar, så går øvelsen automatisk videre til næste runde eller resultatskærmen efter ca. 1,2 sekunder. Knappen "Videre" vises ikke.
3. Givet et forkert svar, en udløbet tid eller "Vis svar", så er alt som i dag: det rigtige svar vises, og spilleren går videre med "Videre".
4. Lukkes øvelsen, inden den automatiske overgang sker, så sker overgangen ikke.
5. På enheder, der understøtter vibration, giver et rigtigt svar en kort vibration (højst 40 ms). Hvor det ikke understøttes (fx iPhone), sker der intet, og der vises ingen fejl.

### Øvelsessucces
6. På resultatskærmen tælles antallet af rigtige op fra 0 til resultatet (højst 1 sekund), og en ring tegnes rundt om tallet i forhold til andelen af rigtige.
7. Stiger niveauet, vises et tydeligt mærke "Niveau op!" med det nye niveau, der glider ind.
8. Ved en fejlfri øvelse (alle runder rigtige) vises en kort konfetti i appens egne farver, højst 2 sekunder. Den dækker ikke knapperne og kan ikke trykkes på.

### Dagens træning
9. Givet at den sidste af dagens tre foreslåede øvelser lige er gennemført, så vises efter resultatskærmen en særlig skærm, "Dagens træning er klaret", med:
   - dage i træk, der tælles én op
   - ugeoversigten, hvor dagens prik fyldes ud
   - en knap til forsiden
10. Skærmen vises højst én gang pr. dag. Ekstra øvelser bagefter viser den ikke igen.

### Lyd
11. Ved rigtigt svar spilles en kort, blød tone. Ved niveau op og ved "Dagens træning er klaret" spilles en lille melodi (højst 1,5 sekunder).
12. Lyden er slået til fra start for børn og fra for voksne. Den kan slås til og fra under Fremgang, og valget gemmes på enheden.
13. Lydene laves af appen selv og virker uden net. Uden lyd (slået fra eller ikke tilladt af telefonen) virker alt andet uændret.

### Fælles
14. Er "reduceret bevægelse" slået til på telefonen, vises ✓, "Rigtigt!", resultater og skærmene uden animation og uden konfetti. Den automatiske overgang og lyden er uændrede.
15. Effekterne tager ikke tid fra uret i hovedregning. Uret stopper ved svar, som i dag.
16. Alt virker i lyst og mørkt tema og overholder principperne (trykflader, ingen eksterne filer, offline).

## Uden for scope
- Badges, point, præmier eller ranglister.
- Vibration på iPhone.
- Valg af andre lyde eller lydstyrke.
- Animationer ved forkerte svar.

## Åbne spørgsmål
Ingen.
