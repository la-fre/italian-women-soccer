# Italian women's football – calendar feeds

iCalendar feeds with top-level Italian women's football matches (Serie A Women, Coppa Italia, Supercoppa, Italian clubs in Europe, the national team) plus every match of the FIFA Women's World Cup 2027, each with where to watch it live for free.

| Feed | URL | Contents |
|---|---|---|
| Main | `https://la-fre.github.io/italian-women-soccer/calendar.ics` | All published matches except Italy's |
| Italy | `https://la-fre.github.io/italian-women-soccer/italia.ics` | Italy women's national team matches |

Overview of published and pending matches: `https://la-fre.github.io/italian-women-soccer/`

## Publication rule

A match is published only when its date, kick-off time and live broadcaster are confirmed and watching it is free for the user: free platforms (including free-account ones) or subscriptions the user already has (`publish_access` in `data/matches.json`). Other matches are tracked as pending until confirmed.

## Layout

- `data/matches.json`: tracked matches, each with sources and confirmation status.
- `scripts/build_ics.py`: validates the data and generates `docs/calendar.ics`, `docs/italia.ics` and `docs/index.html` (Python standard library only).
- `CLAUDE.md`: instructions for the agent that updates the data daily.
- GitHub Pages serves `docs/` from `main`.

Rebuild locally:

```sh
python3 scripts/build_ics.py
```

## Subscribing in Google Calendar

On the web (calendar.google.com, also from a phone in "Desktop site" mode): **Other calendars → + → From URL**, paste a feed URL. Do it once per feed. In the Android app: Settings → the calendar → enable "Sync".

Google ignores colours set inside a subscribed feed, which is why Italy's matches have their own feed: give it the **Peacock** colour from the calendar's settings in Google Calendar. Apple Calendar picks up the colour from the feed.

Google refreshes subscribed feeds roughly every 8–24 hours, so changes are not instant.

Event text in the calendar is in Italian; everything else in this repo is in English.
