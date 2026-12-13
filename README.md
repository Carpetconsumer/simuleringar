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

## Regel: inget om elever

Repot är publikt. Inga elevnamn, initialer, klasskoder, resultat eller annat om elever, varken i filer eller i commit-meddelanden. Bygget stoppar om en fil innehåller en klasskod (t.ex. `Sh7e`, `12E`).

## Google Sites

Startsidan i Google Sites bäddar in sajtens adress (Infoga → Bädda in → Via webbadress). Inbäddad öppnar varje simulering i en ny flik, så att den får hela skärmen och Helskärm fungerar.
