# Istruzioni per l'agente che aggiorna il calendario

Questo repo pubblica un feed iCalendar (`docs/calendar.ics`, servito da GitHub Pages) con le partite di vertice del calcio femminile italiano e dove vederle in diretta. Il feed viene letto da Google Calendar: quello che scrivi qui finisce nel calendario di una persona, quindi **l'accuratezza viene prima della completezza**.

## Ambito

Includi:
- Serie A Women (tutte le partite)
- Coppa Italia Women dagli ottavi in poi
- Supercoppa Women
- Serie A Women's Cup
- UEFA Women's Champions League: partite delle squadre italiane
- UEFA Women's Europa Cup: partite delle squadre italiane
- Nazionale femminile maggiore (ufficiali e amichevoli)

Orizzonte: dalle partite di oggi fino a circa 6 settimane avanti. Le partite già giocate restano nel file: non cancellarle.

## Piattaforme di interesse

La persona guarda **gratis** (RaiPlay/Rai, DAZN con solo account, FIFA+ (dentro DAZN, gratis con account), UEFA.tv (gratis con registrazione), YouTube/siti dei club, altre piattaforme gratuite con registrazione) oppure con gli abbonamenti che ha già: **Disney+, Prime Video, Sky Go**.

UEFA.tv e FIFA+ trasmettono in diretta solo dove nessuna emittente locale ha i diritti, quindi spesso non in Italia. Indicali come canale solo se una fonte dice che la partita è visibile **in Italia** su quella piattaforma. Riporta comunque il canale qualunque esso sia; nel campo `access` usa `free` se è gratis, `subscription` se serve un abbonamento, `unknown` se non è chiaro.

## Regole sui dati (obbligatorie)

1. **Ogni partita deve avere almeno una fonte** (`sources`) che riporti data e orario. Preferisci fonti ufficiali: figc.it (news e circolari Divisione Serie A Femminile), uefa.com, siti dei club. Poi testate sportive affidabili.
2. **Non inventare mai un canale.** Se non è annunciato: `broadcast: []` e `broadcast_status: "none_announced"` (la fonte ufficiale non ne indica) oppure `"unknown"` (non c'è ancora un palinsesto). Usa `"probable"` solo per una regola esplicita e stabile (es. "tutta la Serie A Women è su DAZN") o per una prassi consolidata, e spiega il motivo in `notes`.
3. **Orario:** `time_status: "confirmed"` solo con una fonte ufficiale o con più fonti concordi; altrimenti `"provisional"`.
4. **`id` stabili:** non cambiare mai l'`id` di una partita già presente, anche se cambiano data o orario. Formato: `competizione-stagione-turno-casa-trasferta`, minuscole e trattini (es. `seriea-2627-g11-inter-juventus`).
5. `kickoff` in ISO 8601 con fuso italiano: `+01:00` in inverno, `+02:00` con l'ora legale.
6. Se una partita viene rinviata a data da destinarsi, lasciala con i dati attuali e scrivilo in `notes`. Se viene annullata, rimuovila.
7. Aggiorna `updated_at` (data di oggi) solo se hai cambiato qualcosa.

## Procedura a ogni esecuzione

1. Leggi `data/matches.json`.
2. Cerca sul web: programmazione e circolari della Serie A Women e della Coppa Italia, palinsesti "dove vederla", calendario UWCL delle italiane, impegni della Nazionale. Concentrati su ciò che manca o è da confermare (canali `unknown`/`probable`, orari `provisional`) e sulle prossime settimane.
3. Modifica `data/matches.json` seguendo le regole sopra.
4. Esegui `python3 scripts/build_ics.py`. Se fallisce, correggi i dati finché passa. Non modificare lo script per far passare dati sbagliati.
5. Se ci sono modifiche, fai commit su `main` con un messaggio che elenca cosa è cambiato (es. `Aggiorna: canale Inter-Juventus (Rai 2), orari 12ª giornata`) e push. Se non è cambiato nulla, non fare commit.
6. Alla fine riassumi in poche righe cosa hai aggiunto o cambiato, oppure scrivi "nessuna novità".

## Cosa non fare

- Non toccare `scripts/` né la struttura del JSON, salvo richiesta esplicita della persona.
- Non aggiungere file oltre a quelli generati da `build_ics.py`.
- Non fare force-push e non riscrivere la storia.
