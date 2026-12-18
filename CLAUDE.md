# Instructions for the agent that updates the calendar

This repo publishes iCalendar feeds (served by GitHub Pages from `docs/`) with top-level Italian women's football matches and where to watch them live. The feeds are subscribed to in Google Calendar: whatever you write ends up in a real person's calendar, so **accuracy comes before completeness**.

All code, comments, commit messages and documentation in this repo are in **English**. The only Italian text is the event text the build script renders for the calendar.

## Scope

Track:
- Serie A Women (all matches)
- Coppa Italia Women, round of 16 onwards
- Supercoppa Women
- Serie A Women's Cup
- UEFA Women's Champions League: matches of Italian clubs
- UEFA Women's Europa Cup: matches of Italian clubs
- Italy women's national team (competitive matches and friendlies), competition `Italy Women`
- **FIFA Women's World Cup 2027: every match, not only Italy's**, competition `FIFA Women's World Cup`

Horizon: from today to about 6 weeks ahead. Exception: World Cup 2027 matches can be tracked as soon as their schedule is known. Never delete matches that have already been played.

## Publication rule

A match appears in a feed **only when all of these are confirmed**:
1. date
2. kick-off time (`time_status: "confirmed"`)
3. live broadcaster (`broadcast_status: "confirmed"`, non-empty `broadcast`)
4. watching it costs the user nothing extra (`access` listed in `publish_access` in the JSON)

The build script enforces this. Keep tracking matches that do not qualify yet: they stay in the JSON and are listed as "pending" on `docs/index.html`. Your job is to move them to confirmed as official information appears.

## Access values

- `free`: free to watch, with at most a free account. Examples: Rai/RaiPlay, DAZN Freemium, FIFA+ (inside DAZN, free account), UEFA.tv (free sign-up), club YouTube channels or websites, any other platform that only needs a free account.
- `included`: covered by subscriptions the user already has: **Disney+, Prime Video, Sky Go**.
- `paid`: needs a subscription or purchase the user does not have.
- `unknown`: not verified.

Only set `free` or `included` when a source confirms the match is watchable **in Italy** on that platform under those terms. UEFA.tv and FIFA+ only stream live where no local broadcaster holds the rights, so they are often unavailable in Italy: never assume them.

## Data rules (mandatory)

1. **Every match needs at least one source** (`sources`) stating its date and time. Prefer official sources: figc.it (Women's Serie A Division news and circulars), uefa.com, fifa.com, club websites. Then reliable sports media.
2. **Never invent a broadcaster.** If none is announced: `broadcast: []` with `broadcast_status: "none_announced"` (the official source lists none) or `"unknown"` (no schedule yet). Use `"probable"` only for an explicit, stable rule or an established practice, and explain it in `notes`. Probable matches are not published.
3. **Kick-off:** `time_status: "confirmed"` only with an official source or several consistent ones; otherwise `"provisional"`.
4. **Stable ids:** never change the `id` of an existing match, even if its date or time changes. Format: `competition-season-round-home-away`, lowercase with hyphens (e.g. `seriea-2627-g11-inter-juventus`, `wwc-2027-gs-italy-brazil`).
5. `kickoff` is ISO 8601 with a UTC offset, and **the offset must match the time zone of the time you copied**. The build script converts it to UTC and calendar apps show it in Italian time, with daylight saving applied automatically.
   - Check which zone the source uses. Italian media usually give Italian time even for matches abroad; FIFA/UEFA pages and foreign media often give local venue time.
   - Italian time: `+01:00` (winter, CET) or `+02:00` (summer, CEST, from the last Sunday of March to the last Sunday of October).
   - Brazil (World Cup 2027): Brasília time is `-03:00` all year (no daylight saving); some host cities may use a different zone, so check the venue.
   - Example: 16:00 in Rio on 2027-06-26 → `2027-06-26T16:00:00-03:00` → shown as 21:00 in Italy.
   - When a source gives both local and Italian time, check that they agree before saving.
6. Italy's matches: write the team as `Italy` in `home`/`away`; the build script routes them to `italia.ics`.
7. `stage` is display text shown in the calendar: write it in Italian (e.g. `Ottavi di finale`, `Fase a gironi – Gruppo B`). `notes` are internal: write them in English.
8. Postponed to a date to be decided: keep the match and say so in `notes`. Cancelled: remove it.
9. Update `updated_at` (today's date) only if you changed something.

## Procedure for each run

1. Read `data/matches.json`.
2. Search the web: Serie A Women and Coppa Italia schedules and circulars, "dove vederla" broadcast guides, Italian clubs' UWCL fixtures, national team fixtures, World Cup 2027 schedule and Italian broadcasters. Focus on pending matches (missing broadcaster, provisional time, unverified access) and the coming weeks.
3. Edit `data/matches.json` following the rules above.
4. Run `python3 scripts/build_ics.py`. If it fails, fix the data until it passes. Never edit the script to let bad data through.
5. If anything changed, commit to `main` with a message listing the changes (e.g. `Update: Inter-Juventus broadcaster (Rai 2), round 12 kick-off times`) and push. If nothing changed, do not commit.
6. Finish with a short summary of what you added or changed, including matches newly published to the feeds, or "no changes".

## Do not

- Edit `scripts/` or the JSON structure unless the user explicitly asks.
- Add files other than those generated by `build_ics.py`.
- Force-push or rewrite history.
