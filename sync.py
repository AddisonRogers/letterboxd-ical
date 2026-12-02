"""Write watchlist.ics: upcoming release dates for a public Letterboxd watchlist."""
import html, os, re, sys, time, urllib.request
from datetime import date, datetime, timezone

BASE = "https://letterboxd.com"


def fetch(path):
    # Any HTTP error raises and aborts the run, so a blocked scrape never overwrites a good calendar.
    time.sleep(1)  # be polite
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "watchlist-calendar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def parse_watchlist(page):
    """Return ([(slug, name)], next_page_path_or_None)."""
    films = [(slug, html.unescape(name)) for name, slug in
             re.findall(r'data-item-name="([^"]*)" data-item-slug="([^"]+)"', page)]
    nxt = re.search(r'<a class="next" href="([^"]+)"', page)
    return films, nxt and nxt[1]


def maybe_upcoming(name, today):
    # shortcut: films dated 2+ years back are assumed released everywhere; drop this filter if re-releases or late local releases matter.
    year = re.search(r"\((\d{4})\)$", name)
    return not year or int(year[1]) >= today.year - 1


def parse_releases(page, country, types):
    """Return {type: earliest date in country}, or None if the page has no release table."""
    _, found, table = page.partition('id="tab-panel-releases-by-date"')
    if not found:
        return None
    table = table.partition('id="tab-panel-releases-by-country"')[0]
    out = {}
    parts = re.split(r'class="release-table-title">([^<]+)<', table)
    for kind, body in zip(parts[1::2], parts[2::2]):
        if kind not in types:
            continue
        for row in body.split('<h5 class="date">')[1:]:
            if country in map(html.unescape, re.findall(r'class="name">([^<]*)<', row)):
                d = datetime.strptime(row.partition("<")[0].strip(), "%d %b %Y").date()
                out[kind] = min(d, out.get(kind, d))
    return out


def fold(line):
    # RFC 5545: lines max 75 octets, continuations start with a space.
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode()) > 75:
            out.append(cur)
            cur = " "
        cur += ch
    return "\r\n".join(out + [cur])


def escape(text):
    return text.replace("\\", "\\\\").replace(";", chr(92) + ";").replace(",", "\\,")


def to_ics(events, now):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//letterboxd-ical//EN", "X-WR-CALNAME:Letterboxd watchlist"]
    for day, slug, name, kind in sorted(events):
        lines += ["BEGIN:VEVENT",
                  f"UID:{slug}-{kind.replace(' ', '-').lower()}@letterboxd-ical",
                  f"DTSTAMP:{now:%Y%m%dT%H%M%SZ}",
                  f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
                  "SUMMARY:" + escape(f"🎬 {name} ({kind})"),
                  f"URL:{BASE}/film/{slug}/",
                  "TRANSP:TRANSPARENT",
                  "END:VEVENT"]
    return "\r\n".join(map(fold, lines + ["END:VCALENDAR"])) + "\r\n"


def main():
    user = os.environ.get("LETTERBOXD_USER")
    country = os.environ.get("COUNTRY")
    if not user or not country:
        sys.exit("Set LETTERBOXD_USER and COUNTRY (as Letterboxd spells it, e.g. UK, USA, Germany).")
    types = [t.strip() for t in (os.environ.get("RELEASE_TYPES") or "Theatrical,Theatrical limited,Digital").split(",")]
    today = date.today()

    films, path = [], f"/{user}/watchlist/"
    while path:
        found, path = parse_watchlist(fetch(path))
        films += found
    if not films:
        sys.exit("No films found: watchlist empty/private, or Letterboxd changed its markup. Calendar left untouched.")

    candidates = [f for f in films if maybe_upcoming(f[1], today)]
    events, tables = [], 0
    for slug, name in candidates:
        releases = parse_releases(fetch(f"/film/{slug}/"), country, types)
        if releases is None:
            continue
        tables += 1
        events += [(day, slug, name, kind) for kind, day in releases.items() if day >= today]
    if candidates and not tables:
        sys.exit("No release tables on any film page: markup probably changed. Calendar left untouched.")

    os.makedirs("public", exist_ok=True)
    with open("public/watchlist.ics", "w", encoding="utf-8", newline="") as f:
        f.write(to_ics(events, datetime.now(timezone.utc)))
    print(f"{len(films)} films, {len(candidates)} checked, {len(events)} upcoming events")


if __name__ == "__main__":
    main()
