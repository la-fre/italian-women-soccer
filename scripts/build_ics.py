#!/usr/bin/env python3
"""Valida data/matches.json e genera docs/calendar.ics e docs/index.html.

Solo libreria standard. Uso:  python3 scripts/build_ics.py
Esce con codice 1 (senza scrivere nulla) se i dati non sono validi.
"""
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "matches.json"
OUT_ICS = ROOT / "docs" / "calendar.ics"
OUT_HTML = ROOT / "docs" / "index.html"

COMPETITIONS = {
    "Serie A Women", "Coppa Italia Women", "Supercoppa Women",
    "Serie A Women's Cup", "UEFA Women's Champions League",
    "UEFA Women's Europa Cup", "Nazionale femminile", "FIFA Women's Champions Cup",
}
TIME_STATUS = {"confirmed", "provisional"}
BROADCAST_STATUS = {"confirmed", "probable", "none_announced", "unknown"}
ACCESS = {"free", "subscription", "unknown"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{4,100}$")
DURATION = timedelta(hours=2)


def validate(doc):
    errors = []
    matches = doc.get("matches")
    if not isinstance(matches, list):
        return ["'matches' deve essere una lista"]
    seen = set()
    for i, m in enumerate(matches):
        where = f"matches[{i}] ({m.get('id', '?')})"
        for key in ("id", "competition", "stage", "home", "away", "kickoff",
                    "time_status", "broadcast", "broadcast_status", "access", "sources"):
            if key not in m:
                errors.append(f"{where}: manca '{key}'")
        if errors and errors[-1].startswith(where):
            continue
        if not ID_RE.match(m["id"]):
            errors.append(f"{where}: id non valido (minuscole, cifre, trattini)")
        if m["id"] in seen:
            errors.append(f"{where}: id duplicato")
        seen.add(m["id"])
        if m["competition"] not in COMPETITIONS:
            errors.append(f"{where}: competizione '{m['competition']}' non ammessa")
        try:
            dt = datetime.fromisoformat(m["kickoff"])
            if dt.tzinfo is None:
                errors.append(f"{where}: kickoff senza fuso orario")
        except ValueError:
            errors.append(f"{where}: kickoff non è una data ISO 8601")
        if m["time_status"] not in TIME_STATUS:
            errors.append(f"{where}: time_status non valido")
        if m["broadcast_status"] not in BROADCAST_STATUS:
            errors.append(f"{where}: broadcast_status non valido")
        if m["access"] not in ACCESS:
            errors.append(f"{where}: access non valido")
        if not isinstance(m["broadcast"], list):
            errors.append(f"{where}: broadcast deve essere una lista")
        elif m["broadcast_status"] in ("confirmed", "probable") and not m["broadcast"]:
            errors.append(f"{where}: broadcast vuoto ma stato '{m['broadcast_status']}'")
        src = m["sources"]
        if not isinstance(src, list) or not src or not all(
                isinstance(s, str) and s.startswith(("https://", "http://")) for s in src):
            errors.append(f"{where}: serve almeno una fonte http(s)")
    return errors


def esc(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """Spezza le righe a 75 ottetti come richiesto da RFC 5545."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not parts else 74):
            parts.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    parts.append(cur.decode("utf-8"))
    return "\r\n ".join(parts)


def utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def broadcast_label(m):
    if m["broadcast_status"] == "none_announced":
        return "nessuna diretta annunciata"
    if m["broadcast_status"] == "unknown" or not m["broadcast"]:
        return "canale da confermare"
    label = ", ".join(m["broadcast"])
    return label + (" (probabile)" if m["broadcast_status"] == "probable" else "")


def summary(m):
    short = {"Coppa Italia Women": "Coppa Italia W", "Serie A Women": "Serie A W",
             "Supercoppa Women": "Supercoppa W",
             "UEFA Women's Champions League": "UWCL"}.get(m["competition"], m["competition"])
    flag = "" if m["time_status"] == "confirmed" else " [orario provv.]"
    return f"{m['home']}–{m['away']} · {short} · {broadcast_label(m)}{flag}"


def build_ics(doc, now):
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//la-fre//italian-women-soccer//IT",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        "X-WR-CALNAME:Calcio femminile italiano",
        "X-WR-CALDESC:Partite di vertice del calcio femminile italiano con canali di diretta",
        "X-WR-TIMEZONE:Europe/Rome",
        "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H",
    ]
    for m in sorted(doc["matches"], key=lambda x: x["kickoff"]):
        start = datetime.fromisoformat(m["kickoff"])
        desc = [
            f"{m['competition']} – {m['stage']}",
            f"Diretta: {broadcast_label(m)}",
            "Orario confermato" if m["time_status"] == "confirmed" else "Orario provvisorio",
        ]
        if m.get("notes"):
            desc.append(m["notes"])
        desc.append("Fonti: " + " ".join(m["sources"]))
        ev = [
            "BEGIN:VEVENT",
            f"UID:{m['id']}@la-fre.github.io",
            f"DTSTAMP:{utc(now)}",
            f"DTSTART:{utc(start)}",
            f"DTEND:{utc(start + DURATION)}",
            f"SUMMARY:{esc(summary(m))}",
            f"DESCRIPTION:{esc(chr(10).join(desc))}",
        ]
        if m.get("venue"):
            ev.append(f"LOCATION:{esc(m['venue'])}")
        ev.append("END:VEVENT")
        lines += ev
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


def build_html(doc):
    rows = []
    for m in sorted(doc["matches"], key=lambda x: x["kickoff"]):
        start = datetime.fromisoformat(m["kickoff"])
        when = start.strftime("%d/%m/%Y %H:%M") + ("" if m["time_status"] == "confirmed" else " (provv.)")
        rows.append(
            "<tr><td>{}</td><td>{}–{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(when), html.escape(m["home"]), html.escape(m["away"]),
                html.escape(m["competition"]), html.escape(broadcast_label(m))))
    return f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Calcio femminile italiano – calendario</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:0 auto;padding:24px 16px;color:#13242e}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:left}}
code{{overflow-wrap:anywhere}}</style></head><body>
<h1>Calcio femminile italiano</h1>
<p>Feed da aggiungere al calendario: <code>https://la-fre.github.io/italian-women-soccer/calendar.ics</code></p>
<p>Aggiornato al {html.escape(doc.get('updated_at', ''))}. Orari italiani.</p>
<table><thead><tr><th>Quando</th><th>Partita</th><th>Competizione</th><th>Diretta</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
</body></html>
"""


def main():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    errors = validate(doc)
    if errors:
        print("Dati non validi:", *errors, sep="\n  - ", file=sys.stderr)
        sys.exit(1)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    OUT_ICS.parent.mkdir(parents=True, exist_ok=True)
    OUT_ICS.write_text(build_ics(doc, now), encoding="utf-8", newline="")
    OUT_HTML.write_text(build_html(doc), encoding="utf-8")
    print(f"OK: {len(doc['matches'])} partite -> {OUT_ICS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
