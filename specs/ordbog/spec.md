# Spec: Indbygget ordbog

Status: **Godkendt 17.12.2026**

Bygger på `specs/grundlag/spec.md` og `specs/version-2/spec.md`. Deres acceptkriterier gælder fortsat, medmindre denne spec ændrer dem udtrykkeligt.

## Formål
Ordkæde afviser mange rigtige danske ord, fordi den kun kender appens egen liste på 505 ord. Det samme gælder alternative løsninger i Anagram. Det er frustrerende for alle tre spillere.

Appen skal i stedet godkende alle almindelige danske ord, også bøjningsformer, men stadig bygge opgaverne af kendte, almindelige ord.

## Brugerhistorier
1. Som spiller vil jeg have, at et rigtigt dansk ord godkendes i Ordkæde, så jeg ikke bliver afvist, når jeg har ret.
2. Som spiller vil jeg have et andet rigtigt ord med de samme bogstaver godkendt i Anagram.
3. Som barn vil jeg stadig få opgaver med ord, jeg kender.
4. Som spiller vil jeg kunne bruge appen uden net, også med ordbogen.

## Acceptkriterier

### Ordkæde
1. Givet en hvilken som helst spillertype, når spilleren skifter et bogstav, så godkendes det nye ord, hvis det er et dansk ord i ordbogen med samme længde. Bøjningsformer tæller med, fx "huse" og "kats".
2. Alle ord på den godkendte ordkædeliste (505 ord) godkendes fortsat.
3. Egennavne (fx byer og fornavne) og forkortelser godkendes ikke.
4. Grove ord og bandeord sorteres ikke fra; ordbogen er den samme for alle spillertyper.
5. Et ord, der ikke er i ordbogen, afvises som i dag: med en venlig besked, uden at tælle som fejl.
6. Start- og slutord og kæden, som "Vis svar" viser, tages fortsat kun fra den godkendte liste. For børn tages de kun fra børnelisten. Antallet af skridt pr. niveau er uændret (version 2, AK 18).
7. En kæde, der går gennem ord fra ordbogen, som ikke står på listen, godkendes, når slutordet nås.

### Anagram
8. Givet et anagram, når spilleren lægger bogstaverne til et andet dansk ord i ordbogen med præcis de samme bogstaver, så godkendes det som rigtigt. Egennavne og forkortelser godkendes ikke.
9. Ord, der i dag godkendes, godkendes fortsat.

### Fælles
10. Ordbogen ligger i appen og virker uden net efter første besøg.
11. Appen må ikke blive mærkbart langsommere at åbne. `index.html` og ordbogsdata må tilsammen højst vokse med 150 KB, og forsiden skal vises lige så hurtigt som før i testene.
12. Ordbogens kilde og licens fremgår af repositoryet (licensfil og et afsnit i README).

## Uden for scope
- Forklaring eller betydning af ord.
- Opslag på nettet.
- En knap til at godkende et ukendt ord alligevel.
- Filter for grove ord.
- Ændringer i Find ordet, hvor det rigtige ord altid er givet.
- Ord på mere end 4 bogstaver i Ordkæde.

## Åbne spørgsmål
Ingen.
