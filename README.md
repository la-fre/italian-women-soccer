# Calcio femminile italiano – feed calendario

Feed iCalendar con le partite di vertice del calcio femminile italiano (Serie A Women, Coppa Italia, Supercoppa, coppe europee delle italiane, Nazionale) e dove vederle in diretta.

**Feed:** `https://la-fre.github.io/italian-women-soccer/calendar.ics`

## Come funziona

- `data/matches.json`: i dati, ognuno con fonte, stato dell'orario e stato del canale.
- `scripts/build_ics.py`: convalida i dati e genera `docs/calendar.ics` e `docs/index.html` (solo libreria standard di Python).
- `CLAUDE.md`: istruzioni per l'agente che aggiorna i dati ogni giorno.
- GitHub Pages pubblica la cartella `docs/` del branch `main`.

Rigenerare a mano:

```sh
python3 scripts/build_ics.py
```

## Iscriversi da Google Calendar

Dal web (calendar.google.com, anche da telefono in modalità "Sito desktop"): **Altri calendari → + → Da URL**, incolla il link del feed. Sull'app Android poi: Impostazioni → il calendario → attiva "Sincronizza".

Google rilegge i feed ogni 8–24 ore circa, quindi le modifiche non arrivano subito.

## Titoli degli eventi

`Casa–Trasferta · Competizione · Canale`, con queste diciture quando il canale non è noto:
- `canale da confermare`: palinsesto non ancora uscito
- `nessuna diretta annunciata`: la fonte ufficiale non indica dirette
- `(probabile)`: dedotto da una regola o prassi, non ancora ufficiale
- `[orario provv.]`: orario non ancora ufficiale
