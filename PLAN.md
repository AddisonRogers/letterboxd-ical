# Plan

## Flow
GitHub Actions (Mondays) → scrape watchlist pages → fetch each recent film page →
read its release table for one country → keep dates >= today → write `.ics` → commit.

## Choices made
| Area | Choice | Why |
|---|---|---|
| Watchlist source | Scrape public HTML | Official API needs approval |
| Release dates | Letterboxd film page | No second service or API key (alternative: TMDB API) |
| Hosting | File in the repo, served by raw.githubusercontent.com | Nothing to host |
| Runner | GitHub Actions cron | No server |
| Language | Python standard library | No dependencies |
| Failures | Abort, keep previous calendar | A broken scrape must not empty the calendar |
| Events | All-day, one per film per release type, earliest date in country | Re-releases ignored |

## Open decisions
- Country and release types.
- Public repo (exposes watchlist dates) vs. self-hosting.
- Past releases disappear at the next run. Keep them instead?
- Films with no date in your country are skipped. Fall back to another country?

## Known limits
- Letterboxd markup changes or bot blocking (notably of GitHub runner IPs) will fail the run.
  Fallback: run `sync.py` from a systemd timer at home and publish the file from there.
- Check Letterboxd's terms of use for automated access.
- Films dated two or more years back are not checked.
