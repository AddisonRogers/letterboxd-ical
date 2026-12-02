# letterboxd-ical

Weekly job: reads a public Letterboxd watchlist, finds upcoming release dates, writes `public/watchlist.ics`.

## Setup

1. Push this to a **public** GitHub repo.
2. Settings → Secrets and variables → Actions → **Variables**:
   - `LETTERBOXD_USER`: your Letterboxd username
   - `COUNTRY`: as Letterboxd spells it (`UK`, `USA`, `Germany`, ...)
   - `RELEASE_TYPES` (optional): default `Theatrical,Theatrical limited,Digital`; also `Premiere`, `Physical`, `TV`
3. Actions → weekly sync → Run workflow.
4. Subscribe your calendar app to
   `https://raw.githubusercontent.com/<owner>/<repo>/main/public/watchlist.ics`

## Local run

    LETTERBOXD_USER=you COUNTRY=UK python3 sync.py
    python3 -m unittest

Needs Python 3 only.
