#!/usr/bin/env python3
"""Validate data/matches.json and build the calendar feeds.

Outputs (in docs/, served by GitHub Pages):
  calendar.ics  - publishable matches, Italy national team excluded
  italia.ics    - publishable matches of the Italy national team
  index.html    - overview of published and pending matches

A match is published only when date, kick-off time and broadcaster are all
confirmed and the viewing access is one of `publish_access` (see the JSON).
Everything else stays in the JSON as "pending" and is not exported.

Standard library only. Usage:  python3 scripts/build_ics.py
Exits with status 1, writing nothing, if the data is invalid.
"""
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "matches.json"
DOCS = ROOT / "docs"
BASE_URL = "https://la-fre.github.io/italian-women-soccer"

COMPETITIONS = {
    "Serie A Women", "Coppa Italia Women", "Supercoppa Women",
    "Serie A Women's Cup", "UEFA Women's Champions League",
    "UEFA Women's Europa Cup", "Italy Women", "FIFA Women's World Cup",
    "FIFA Women's Champions Cup",
}
SHORT_NAMES = {
    "Serie A Women": "Serie A W", "Coppa Italia Women": "Coppa Italia W",
    "Supercoppa Women": "Supercoppa W", "UEFA Women's Champions League": "UWCL",
    "UEFA Women's Europa Cup": "UWEC", "Italy Women": "Nazionale",
    "FIFA Women's World Cup": "Mondiale 2027",
}
TIME_STATUS = {"confirmed", "provisional"}
BROADCAST_STATUS = {"confirmed", "probable", "none_announced", "unknown"}
ACCESS = {"free", "included", "paid", "unknown"}
ITALY_NAMES = {"italy", "italia"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{4,100}$")
REQUIRED = ("id", "competition", "stage", "home", "away", "kickoff", "time_status",
            "broadcast", "broadcast_status", "access", "sources")
DURATION = timedelta(hours=2)
PEACOCK = "#039BE5"  # Google Calendar "Peacock"


# ---------------------------------------------------------------- validation

def validate(doc):
    errors = []
    allowed = doc.get("publish_access")
    if not isinstance(allowed, list) or not set(allowed) <= ACCESS:
        errors.append("'publish_access' must be a list of access values")
    matches = doc.get("matches")
    if not isinstance(matches, list):
        return errors + ["'matches' must be a list"]
    seen = set()
    for i, m in enumerate(matches):
        where = f"matches[{i}] ({m.get('id', '?')})"
        missing = [k for k in REQUIRED if k not in m]
        if missing:
            errors.append(f"{where}: missing {', '.join(missing)}")
            continue
        if not ID_RE.match(m["id"]):
            errors.append(f"{where}: invalid id (lowercase, digits, hyphens)")
        if m["id"] in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(m["id"])
        if m["competition"] not in COMPETITIONS:
            errors.append(f"{where}: competition '{m['competition']}' not allowed")
        try:
            if datetime.fromisoformat(m["kickoff"]).tzinfo is None:
                errors.append(f"{where}: kickoff has no UTC offset")
        except ValueError:
            errors.append(f"{where}: kickoff is not ISO 8601")
        if m["time_status"] not in TIME_STATUS:
            errors.append(f"{where}: invalid time_status")
        if m["broadcast_status"] not in BROADCAST_STATUS:
            errors.append(f"{where}: invalid broadcast_status")
        if m["access"] not in ACCESS:
            errors.append(f"{where}: invalid access")
        if not isinstance(m["broadcast"], list):
            errors.append(f"{where}: broadcast must be a list")
        elif m["broadcast_status"] in ("confirmed", "probable") and not m["broadcast"]:
            errors.append(f"{where}: empty broadcast with status '{m['broadcast_status']}'")
        src = m["sources"]
        if not isinstance(src, list) or not src or not all(
                isinstance(s, str) and s.startswith(("https://", "http://")) for s in src):
            errors.append(f"{where}: at least one http(s) source is required")
    return errors


# ------------------------------------------------------------------- helpers

def is_publishable(m, allowed_access):
    return (m["time_status"] == "confirmed"
            and m["broadcast_status"] == "confirmed"
            and bool(m["broadcast"])
            and m["access"] in allowed_access)


def pending_reasons(m, allowed_access):
    reasons = []
    if m["time_status"] != "confirmed":
        reasons.append("time not confirmed")
    if m["broadcast_status"] != "confirmed" or not m["broadcast"]:
        reasons.append("broadcaster not confirmed")
    if m["access"] not in allowed_access:
        reasons.append(f"access: {m['access']}")
    return reasons


def is_italy(m):
    return m["home"].lower() in ITALY_NAMES or m["away"].lower() in ITALY_NAMES


def esc(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """Fold lines at 75 octets as required by RFC 5545."""
    if len(line.encode("utf-8")) <= 75:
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


# ------------------------------------------------------------------- outputs
# Event text is in Italian because it is what the user reads in the calendar.

def summary(m):
    short = SHORT_NAMES.get(m["competition"], m["competition"])
    return f"{m['home']}–{m['away']} · {short} · {', '.join(m['broadcast'])}"


def build_ics(matches, name, desc, now, color=None):
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//la-fre//italian-women-soccer//EN",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        f"X-WR-CALNAME:{esc(name)}", f"X-WR-CALDESC:{esc(desc)}",
        "X-WR-TIMEZONE:Europe/Rome",
        "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H",
    ]
    if color:
        # Honoured by Apple Calendar on subscribe; Google ignores it.
        lines.append(f"X-APPLE-CALENDAR-COLOR:{color}")
    for m in sorted(matches, key=lambda x: x["kickoff"]):
        start = datetime.fromisoformat(m["kickoff"])
        text = [f"{m['competition']} – {m['stage']}",
                f"Diretta: {', '.join(m['broadcast'])}",
                "Fonti: " + " ".join(m["sources"])]
        lines += [
            "BEGIN:VEVENT",
            f"UID:{m['id']}@la-fre.github.io",
            f"DTSTAMP:{utc(now)}",
            f"DTSTART:{utc(start)}",
            f"DTEND:{utc(start + DURATION)}",
            f"SUMMARY:{esc(summary(m))}",
            f"DESCRIPTION:{esc(chr(10).join(text))}",
        ]
        if m.get("venue"):
            lines.append(f"LOCATION:{esc(m['venue'])}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


def build_html(doc, published, pending, allowed_access):
    def row(m, extra):
        start = datetime.fromisoformat(m["kickoff"]).strftime("%d/%m/%Y %H:%M")
        cells = [start, f"{m['home']}–{m['away']}", m["competition"],
                 ", ".join(m["broadcast"]) or "—", extra]
        return "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in cells) + "</tr>"

    head = ("<thead><tr><th>Kick-off (Italy)</th><th>Match</th><th>Competition</th>"
            "<th>Broadcast</th><th>{}</th></tr></thead>")
    pub = "".join(row(m, "Italy feed" if is_italy(m) else "main feed")
                  for m in sorted(published, key=lambda x: x["kickoff"]))
    pen = "".join(row(m, "; ".join(pending_reasons(m, allowed_access)))
                  for m in sorted(pending, key=lambda x: x["kickoff"]))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Italian women's football – calendar feeds</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:960px;margin:0 auto;padding:24px 16px;color:#13242e}}
table{{border-collapse:collapse;width:100%;margin-bottom:32px}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:left}}
code{{overflow-wrap:anywhere}}</style></head><body>
<h1>Italian women's football – calendar feeds</h1>
<p>Main feed: <code>{BASE_URL}/calendar.ics</code><br>
Italy national team feed: <code>{BASE_URL}/italia.ics</code></p>
<p>Data updated {html.escape(doc.get('updated_at', ''))}.</p>
<h2>Published</h2><table>{head.format('Feed')}<tbody>{pub}</tbody></table>
<h2>Pending (not in the feeds yet)</h2><table>{head.format('Missing')}<tbody>{pen}</tbody></table>
</body></html>
"""


def main():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    errors = validate(doc)
    if errors:
        print("Invalid data:", *errors, sep="\n  - ", file=sys.stderr)
        sys.exit(1)
    allowed = set(doc["publish_access"])
    published = [m for m in doc["matches"] if is_publishable(m, allowed)]
    pending = [m for m in doc["matches"] if not is_publishable(m, allowed)]
    italy = [m for m in published if is_italy(m)]
    others = [m for m in published if not is_italy(m)]
    now = datetime.now(timezone.utc).replace(microsecond=0)
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "calendar.ics").write_text(
        build_ics(others, "Calcio femminile", "Calcio femminile di vertice, solo partite con diretta gratuita confermata", now),
        encoding="utf-8", newline="")
    (DOCS / "italia.ics").write_text(
        build_ics(italy, "Calcio femminile – Italia", "Partite della Nazionale femminile con diretta gratuita confermata", now, PEACOCK),
        encoding="utf-8", newline="")
    (DOCS / "index.html").write_text(build_html(doc, published, pending, allowed), encoding="utf-8")
    print(f"OK: {len(others)} in calendar.ics, {len(italy)} in italia.ics, {len(pending)} pending")


if __name__ == "__main__":
    main()
