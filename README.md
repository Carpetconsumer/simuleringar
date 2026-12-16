# Fabians simuleringar

Interaktiva simuleringar i kemi och biologi för högstadiet (åk 7–9).

**Sajten:** https://carpetconsumer.github.io/simuleringar/
Den bäddas in på Google Sites-sidan *Fabians simuleringar*, så allt som hamnar i `main` syns där automatiskt.

## Lägga till eller uppdatera en simulering

1. Skapa en mapp med ett kort namn, gemener och bindestreck, t.ex. `elektrokemi/`.
2. Lägg simuleringen som **en fristående fil** `elektrokemi/index.html` (CSS och JS i filen).
3. Sätt i `<head>`:
   ```html
   <title>Galvaniska element</title>
   <meta name="description" content="En mening om vad eleven gör i simuleringen.">
   <meta name="arskurs" content="9">
   <meta name="amne" content="Kemi">
   ```
4. Valfritt: lägg en bild `bild.png` (16:9) i mappen. Annars tar bygget en skärmbild av simuleringen till kortet.
5. Pusha till en egen gren och öppna en pull request mot `main`. När den mergas byggs startsidan om och sajten publiceras (GitHub Actions, ca 1 minut).

Startsidan skrivs aldrig för hand. Den byggs av `scripts/bygg_sajt.py` från mapparna. Bygget lägger också in en husknapp (tillbaka till menyn) före `<h1>` i varje simulering, så den behöver inte finnas i filen.

Testa lokalt:
```sh
python3 scripts/bygg_sajt.py && python3 -m http.server -d _site
```

## Utseende: DS27

Alla simuleringar och startsidan följer DS27, samma designsystem som häften, prov och quiz:
Aptos (med Inter som reserv där Aptos saknas), svart text, blå accent `#0F4761`,
tonad yta `#E6EDF2` för det eleven får (förklaringar), vita ytor med linjer för det eleven gör
(knappar och val), raka hörn. Kemins egna färger (pH, joner, atomer) ändras inte.

Stilen ligger i `scripts/ds27.py` och läggs in i varje `index.html` (filen förblir fristående,
typsnittet är inbäddat). Efter en ändring i `ds27.py`, eller för en ny simulering:
```sh
python3 scripts/ds27.py          # uppdaterar alla simuleringar
python3 scripts/ds27.py --kolla  # visar vilka som saknar DS27
```
Saknar en simulering DS27 lägger bygget in det i den publicerade kopian ändå.

Spelet *Från tallrik till toalett* har DS27 inbyggt i sin egen stil och ritar husknappen själv
(`<meta name="ds27" content="egen">` och `<meta name="simhem" content="egen">`), eftersom det byggs
från egen källkod (Fabians zip i Aktuellt\Matspjälkningen, `python3 build.py`). Byt bara ut `index.html` mot det nya bygget.
Typsnittet byggs med `scripts/typsnitt/bygg_typsnitt.py` (Inter, SIL OFL, lilla l med svans så att Cl inte läses som CI).

## Regel: inget om elever

Repot är publikt. Inga elevnamn, initialer, klasskoder, resultat eller annat om elever, varken i filer eller i commit-meddelanden. Bygget stoppar om en fil innehåller en klasskod (t.ex. `Sh7e`, `12E`).

## Google Sites

Startsidan i Google Sites bäddar in sajtens adress (Infoga → Bädda in → Via webbadress). Inbäddad öppnar varje simulering i en ny flik, så att den får hela skärmen och Helskärm fungerar.
