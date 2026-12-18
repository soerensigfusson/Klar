# Spec: Ingen zoom ved dobbelttryk

Status: **Godkendt 18.12.2026**

Bygger på de øvrige specs. Laves før `specs/succes`.

## Formål
Mange øvelser kræver hurtige tryk på samme sted, fx felter i sudoku og nonogram, taster på tastaturet og knapper i talgåde. På telefonen, især iPhone, zoomer siden ind ved to hurtige tryk, så spillet hopper og man mister overblikket.

## Brugerhistorier
1. Som spiller vil jeg kunne trykke hurtigt flere gange samme sted uden at siden zoomer.
2. Som spiller med dårligt syn vil jeg stadig kunne zoome med to fingre.

## Acceptkriterier
1. To hurtige tryk samme sted zoomer ikke siden, hverken på knapper, felter, tekst eller tom baggrund. Det gælder på alle skærme.
2. Hvert af de to hurtige tryk registreres som et tryk. Fx skifter et nonogramfelt to gange (farvet → ×), og en tast skriver to tegn.
3. Zoom med to fingre virker stadig.
4. To hurtige tryk på en knap, et felt eller en tast markerer ikke tekst.
5. Tryk reagerer uden mærkbar forsinkelse.

## Uden for scope
- At forhindre zoom med to fingre. Det er en tilgængelighedsfunktion.
- Ændringer af layout eller størrelser.

## Åbne spørgsmål
Ingen.
