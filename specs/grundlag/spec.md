# Spec: Klar – grundlag (appen som den er nu)

Status: **Godkendt 16.12.2026**

## Formål
Klar er en brain trainer til daglig brug, 5–10 minutter ad gangen. Den skal give korte, varierede mentale opgaver i fire områder: hukommelse, ord, tal og logik. Sværhedsgraden følger spilleren.

Appen er til Søren (voksen) og hans to døtre på 8 og 10 år, som hver bruger deres egen enhed.

Spec'en beskriver appen, som den er i dag, og er grundlaget for kommende features, der får deres egne specs.

## Brugerhistorier
1. Som ny spiller vil jeg vælge, hvem jeg er, og hvor svært det skal starte, så opgaverne passer fra første dag.
2. Som spiller vil jeg få et dagligt forslag på tre øvelser fra forskellige områder, så jeg ikke skal vælge hver dag.
3. Som spiller vil jeg selv kunne vælge en øvelse i biblioteket, når jeg har lyst til noget bestemt.
4. Som spiller vil jeg have, at sværhedsgraden stiger, når jeg klarer mig godt, så det forbliver en udfordring.
5. Som barn vil jeg have opgaver, der passer til min alder, og ikke straffes for en dårlig runde.
6. Som spiller vil jeg kunne se min fremgang (dage i træk, tid og niveauer), så jeg bliver motiveret.
7. Som spiller vil jeg have appen som et ikon på hjemmeskærmen, der virker uden net.

## Acceptkriterier

### Første start og spillervalg
1. Givet at appen åbnes første gang, når forsiden vises, så ser spilleren først skærmen "Hvem skal spille?" med valgene Voksen, Barn 10–12 år og Barn 7–9 år, og startniveauerne Let, Mellem og Svær. Voksen og Mellem er valgt på forhånd.
2. Når spilleren trykker "Kom i gang", så sættes hver øvelses niveau til en startværdi ud fra spillertype og startniveau:
   - Let giver niveau 1.
   - Mellem giver ca. 40 % af øvelsens højeste niveau (30 % for børn).
   - Svær giver ca. 70 % af øvelsens højeste niveau (50 % for børn).
   - Niveauet er altid mindst 1.
3. Givet at en spiller har fremgang fra før spillervalget fandtes, når spillervalget gennemføres første gang, så sænkes intet eksisterende niveau.
4. Givet at en spiller har valgt spillertype, når "Skift spiller og startniveau" bruges under Fremgang, så vises spillervalget igen med de nuværende valg markeret. Når "Kom i gang" trykkes, sættes alle niveauer til det nye startniveau, også hvis de dermed falder.

### Forside
5. Forsiden viser ugedag og dato samt en hilsen, der passer til tidspunktet (fx "God aften.").
6. Dagens forslag viser tre øvelser fra tre forskellige områder sammen med deres område og niveau. Forslaget skifter fra dag til dag og er det samme hele dagen.
7. En øvelse, der er gennemført i dag, er markeret med ✓ i dagens forslag. Knappens tekst skifter mellem "Start dagens forslag", "Fortsæt dagens forslag" og "Klaret i dag – tag en ekstra runde".
8. Dagens forslag starter med den første øvelse, der ikke er gennemført, og fører derefter videre til de øvrige ikke-gennemførte øvelser.
9. Biblioteket viser alle syv øvelser grupperet efter område: Hukommelse (Mønster, Rækkefølge), Ord (Anagram, Find ordet), Tal (Talrækker, Hovedregning) og Logik (Logisk gitter). Hver øvelse kan startes direkte.

### Fælles for alle øvelser
10. En øvelse består af et fast antal runder. For børn er antallet ca. 60 % af voksnes og aldrig under 2. Antallet fremgår af tabellen nedenfor.
11. Under en øvelse vises område, øvelse og niveau, en statuslinje, "x af y" og en knap til at lukke øvelsen. Lukkes øvelsen, gemmes intet fra den.
12. Efter hvert svar ses det, om svaret var rigtigt, og ved fejl ses det rigtige svar. Spilleren går videre med "Videre".
13. Bruger spilleren "Vis svar" eller "Vis løsning", tæller runden som forkert.
14. Efter sidste runde vises en resultatskærm med:
    - antal rigtige
    - en overskrift efter præstation ("Flot klaret.", "Godt gået." eller "Godt forsøgt.")
    - ændringen i niveau
    - brugt tid
    - knapperne "Næste: …" eller "Én gang til" samt "Til forsiden"
15. Niveauet justeres efter øvelsen:
    - 100 % rigtige giver +2.
    - Mindst 80 % rigtige giver +1.
    - Højst 40 % rigtige giver −1, men kun for voksne.
    - Niveauet holdes altid mellem 1 og øvelsens højeste niveau.
16. En gennemført øvelse registreres på dagens dato sammen med den brugte tid.

### Øvelserne

| Øvelse | Runder (voksen/barn) | Højeste niveau (voksen/barn) |
|---|---|---|
| Mønster | 5 / 3 | 10 / 10 |
| Rækkefølge | 4 / 3 | 10 / 10 |
| Anagram | 5 / 3 | 7 / 5 |
| Find ordet | 5 / 3 | 7 / 5 |
| Talrækker | 6 / 4 | 10 / 8 |
| Hovedregning | 6 / 4 | 10 / 8 |
| Logisk gitter | 2 / 2 | 8 / 8 |

17. **Mønster:**
    - Et antal felter (niveau + 2) i et gitter lyses op og skjules igen.
    - Gitteret er 3×3 på niveau 1–2, 4×4 på niveau 3–5, 5×5 på niveau 6–8 og ellers 6×6.
    - Spilleren markerer præcis det samme antal felter, og "Tjek" kan først bruges, når antallet passer.
    - Ved fejl vises de manglende og de forkerte felter.
    - Børn får 40 % længere tid til at se mønstret.
18. **Rækkefølge:**
    - Felter lyser op ét ad gangen i en rækkefølge på niveau + 2 felter, og det samme felt kommer aldrig to gange lige efter hinanden.
    - Spilleren trykker felterne i samme rækkefølge.
    - Et forkert tryk afslutter runden og viser det felt, der skulle have været det næste.
19. **Anagram:**
    - Et dansk ord vises med bogstaverne blandet, aldrig i den rigtige rækkefølge, og med en kategori som ledetråd.
    - Ordets længde følger niveau og spillertype.
    - Et andet kendt dansk ord med de samme bogstaver godkendes også.
    - Et placeret bogstav kan fjernes igen ved at trykke på det.
20. **Find ordet:**
    - Cirka halvdelen af ordets bogstaver mangler.
    - Bogstavbanken indeholder de manglende bogstaver plus 2 snydebogstaver (3 fra niveau 3), som ikke findes blandt de manglende.
21. **Ordlister:**
    - Voksne får voksenordlisten.
    - Barn 7–9 år får kun børneordlisten med korte hverdagsord.
    - Barn 10–12 år får børneordlisten plus en egen mellemliste med lidt længere ord, der passer til alderen. Barn 10–12 år får aldrig ord fra voksenlisten.
    - Inden for en øvelse gentages et ord ikke, før listen for den ordlængde er brugt op.
22. **Talrækker:**
    - En række tal vises med et spørgsmålstegn til sidst, og spilleren vælger det næste tal blandt fire forskellige svar.
    - Mønstrene trækkes fra spillerens eget niveau og op til to niveauer under, og hver spillertype har sit eget sæt.
    - Samme mønstertype kommer ikke to gange i træk, før alle typer i bunken er brugt.
23. **Hovedregning:**
    - Et regnestykke vises, og spilleren vælger resultatet blandt fire forskellige svar.
    - Stykkerne udvælges, blandes og gentages efter samme regler som i talrækker (punkt 22).
    - Resultater og svarmuligheder er aldrig negative.
    - Barn 7–9 år får plus og minus og først på de høje niveauer gangestykker med 2, 5 og 10.
    - Der er intet ur.
24. **Logisk gitter:**
    - Gitteret er en sudoku på 4×4 på niveau 1–4 og 6×6 (bokse på 2×3) på niveau 5–8. Hver opgave har præcis én løsning.
    - Færre tal er givet på forhånd, jo højere niveauet er.
    - Spilleren vælger et felt og et tal på tastaturet og kan slette igen.
    - Når alle felter er udfyldt, tjekkes gitteret, og forkerte felter markeres.

### Fremgang
25. Fremgang viser antal dage i træk med mindst én gennemført øvelse. Er der intet gennemført i dag, tælles fra i går.
26. Fremgang viser den aktuelle uge (mandag–søndag) med markering af de dage, hvor der er spillet, dagen i dag fremhævet og det samlede antal minutter i ugen.
27. Fremgang viser niveau pr. øvelse som "Niveau x af y" med en bjælke, og spilleren kan selv skrue niveauet op og ned. Knapperne kan ikke bruges ved højeste og laveste niveau.

### Lagring, installation og opdatering
28. Al fremgang gemmes kun på enheden og bevares, når appen lukkes og åbnes igen.
29. Gemt fremgang fra en tidligere version kan altid indlæses efter en opdatering, uden at noget går tabt.
30. Appen kan føjes til hjemmeskærmen på iPhone og Android og åbner da i fuld skærm med eget ikon og navnet "Klar".
31. Efter første besøg kan appen åbnes og alle øvelser spilles uden netforbindelse.
32. En ny version hentes automatisk, når appen åbnes med net, og vises senest ved næste åbning.
33. Appen følger telefonens lyse eller mørke tema.

## Uden for scope
- Profiler eller flere spillere på samme enhed.
- Synkronisering af fremgang mellem enheder eller backup.
- Ur, tastesvar, 9×9-sudoku, påmindelse og nye øvelser. De er beskrevet i `specs/version-2/spec.md`.
- Notifikationer.
- Lyd, animationer ud over små overgange, og belønninger som badges.
- Udgivelse i App Store eller Google Play.

## Åbne spørgsmål
Ingen.
