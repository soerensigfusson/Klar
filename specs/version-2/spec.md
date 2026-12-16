# Spec: Klar – version 2

Status: **Godkendt 16.12.2026**

Bygger på `specs/grundlag/spec.md`. Grundlagets acceptkriterier gælder fortsat, medmindre denne spec ændrer dem udtrykkeligt.

## Formål
Appen er for let for den voksne spiller og kan blive ensformig for alle. Version 2 gør den mere udfordrende for voksne og giver mere variation for alle tre spillere:
- ur og tastesvar i hovedregning
- 9×9-sudoku
- en diskret påmindelse om dagens træning
- fire nye øvelser

## Brugerhistorier
1. Som voksen vil jeg regne på tid og taste svaret selv, så hovedregning bliver en reel udfordring.
2. Som voksen vil jeg kunne arbejde mig op til 9×9-sudoku.
3. Som spiller vil jeg mindes om, at jeg ikke har trænet i dag, når jeg åbner appen.
4. Som spiller vil jeg have flere slags opgaver i alle fire områder, så træningen ikke bliver ensformig.
5. Som barn vil jeg også have de nye øvelser, men i en udgave, der passer til min alder.

## Acceptkriterier

### A. Ur og tastesvar i hovedregning (kun voksne)
1. Givet spillertypen Voksen, når et regnestykke vises i Hovedregning, så taster spilleren resultatet på et taltastatur (0–9, slet og OK) i stedet for at vælge mellem svarmuligheder.
2. OK kan ikke bruges, så længe intet er tastet.
3. Hvert stykke har en synlig nedtælling. Tidsgrænsen afhænger af niveau:

   | Niveau | 1–2 | 3–4 | 5–6 | 7–8 | 9–10 |
   |---|---|---|---|---|---|
   | Sekunder | 8 | 10 | 12 | 15 | 20 |

4. Løber tiden ud, tæller stykket som forkert, og det rigtige resultat vises.
5. Et forkert tastet resultat tæller som forkert, og det rigtige resultat vises.
6. Givet en børnespillertype er Hovedregning uændret: svarmuligheder og intet ur.

### B. 9×9-sudoku (kun voksne)
7. For voksne får Logisk gitter fire nye niveauer, så det højeste niveau bliver 12. Niveau 9–12 er 9×9-sudoku med bokse på 3×3. For børn er det højeste niveau fortsat 8.
8. På niveau 9–12 består øvelsen af ét gitter i stedet for to.
9. Hver 9×9-opgave har præcis én løsning. Antallet af givne tal falder med niveauet: 36, 32, 28 og 25.
10. Når spilleren vælger et felt med et tal, fremhæves alle felter med samme tal. Det gælder kun i 9×9.
11. Tastaturet har 1–9 og slet, og alle taster er mindst 44 px.

### C. Diskret påmindelse
12. Givet at ingen øvelse er gennemført i dag, når forsiden vises, så står der en kort påmindelse under hilsenen:
    - Er der 2 eller flere dage i træk (til og med i går): "Træn i dag for at holde dine x dage i træk."
    - Ellers: "Du har ikke trænet i dag endnu."
13. Påmindelsen forsvinder, så snart en øvelse er gennemført i dag.
14. Påmindelsen er i en neutral tone og ikke fremhævet med advarselsfarver.

### D. Nye øvelser
15. Biblioteket har 11 øvelser fordelt på de fire områder:
    - Hukommelse: Mønster, Rækkefølge, Rumlig rotation
    - Ord: Anagram, Find ordet, Ordkæde
    - Tal: Talrækker, Hovedregning, Talgåde
    - Logik: Logisk gitter, Nonogram

    Dagens forslag kan indeholde alle 11 og består fortsat af tre øvelser fra tre forskellige områder.
16. Alle nye øvelser følger grundlagets fælles regler for runder, svar, "Vis svar"/"Vis løsning", resultatskærm, niveauregulering og fremgang (grundlaget punkt 10–16 og 27).

| Øvelse | Runder (voksen/barn) | Højeste niveau (voksen/barn) |
|---|---|---|
| Rumlig rotation | 6 / 4 | 8 / 6 |
| Ordkæde | 3 / 2 | 6 / 4 |
| Talgåde | 4 / 3 | 6 / 4 |
| Nonogram | 2 / 2 | 8 / 6 |

17. **Rumlig rotation:**
    - En figur af sammenhængende felter vises, og spilleren vælger blandt fire figurer den ene, der er samme figur drejet.
    - Figurerne bliver større og mere uregelmæssige med niveauet.
    - Voksne:
      - fra niveau 3 er de forkerte svar spejlvendte udgaver af figuren
      - fra niveau 5 skjules den oprindelige figur, før svarmulighederne vises
    - Børn:
      - de forkerte svar er altid andre figurer, aldrig spejlinger
      - den oprindelige figur skjules aldrig
18. **Ordkæde:**
    - Spilleren får et startord og et slutord og skal komme fra det ene til det andet ved at skifte ét bogstav ad gangen.
    - Hvert mellemtrin skal være et dansk ord fra appens ordliste.
    - Enhver gyldig kæde godkendes, også en anden end den foreslåede.
    - Antallet af nødvendige skift vokser med niveauet. Børn får kun ord på 3 bogstaver, voksne ord på 3 og 4 bogstaver.
    - Et ord, der ikke er gyldigt eller skifter mere end ét bogstav, afvises med en venlig besked og tæller ikke som fejl.
    - "Vis svar" viser en gyldig kæde.
19. **Talgåde:**
    - Spilleren får nogle tal og et måltal og skal nå måltallet ved at kombinere tallene trinvis med regnearter. Hvert tal skal bruges præcis én gang.
    - Et trin kan fortrydes.
    - Hver opgave har mindst én løsning.
    - Mellemresultater er aldrig negative, og division er kun mulig, når den går op.
    - Talmængden afhænger af spillertype:

      | Spillertype | Tal | Regnearter | Måltal |
      |---|---|---|---|
      | Barn 7–9 år | 3 | + og − | højst 20 |
      | Barn 10–12 år | 4 | +, − og × | højst 50 |
      | Voksen | 4 | +, −, × og ÷ | større på højere niveauer |

20. **Nonogram:**
    - Spilleren udfylder et gitter ud fra talhints på rækker og kolonner. Et tryk farver et felt, et tryk mere markerer det som tomt, og et tredje tryk rydder det.
    - Opgaven er løst, når de farvede felter opfylder alle hints. Hver opgave har præcis én løsning.
    - Gitterstørrelser:

      | Spillertype | Niveau 1–2 | 3–4 | 5–6 | 7–8 |
      |---|---|---|---|---|
      | Voksen | 5×5 | 6×6 | 8×8 | 9×9 |
      | Barn (niveau 1–3 / 4–6) | 4×4 | 5×5 | | |

    - For børn forestiller løsningen altid en genkendelig figur, fx et hjerte eller et hus.
    - *Ændring godkendt 16.12.2026: niveau 7–8 for voksne er 9×9 i stedet for 10×10, så felterne holder 30 px på telefoner fra 360 px bredde.*

### Fælles
21. Alle nye skærme overholder principperne:
    - virker offline
    - trykflader på mindst 44 px; felter i gitre på 8×8 og derover må dog være ned til 30 px (ændring godkendt 16.12.2026)
    - lyst og mørkt tema
    - intet ur for børn
22. Eksisterende fremgang bevares ved opdatering til version 2. Nye øvelser starter på det niveau, spillerens valgte startniveau giver (grundlaget punkt 2).

## Uden for scope
- Ur eller tastesvar i andre øvelser end Hovedregning.
- Ur og tastesvar for børn.
- Blyantsnoter i sudoku.
- Notifikationer uden for appen, kalenderpåmindelser og indstillinger for påmindelsen.
- Valg af tidsgrænse eller hjælpemidler under indstillinger.

## Åbne spørgsmål
Ingen.
