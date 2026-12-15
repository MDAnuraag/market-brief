# Market Brief

A personal market briefing page, updated by scheduled Claude runs.

- **Weekday brief:** about 7 a.m. Central. Overnight moves in Asia and Europe, US futures, resources, regions, climate.
- **Saturday review:** weekly changes across everything, including the fund group and the earnings calendar.
- **Headlines:** the biggest announcements of the period, each with links to several outlets from different regions, plus the official source when there is one.
- **Reading:** recent pieces from the newsletters in `data/watchlist.json`, tagged where they touch something on the watchlist.

## How it works
`index.html` (the departure-board layout; the earlier layout is kept as `classic.html`) reads `data/latest.json`. Each scheduled run follows `CLAUDE.md`, rewrites that file, runs `scripts/update_logs.py`, and pushes. GitHub Pages serves the site.

## Files
- `data/watchlist.json`: instruments, triggers, group keywords, reading feeds, headline outlets. Edit this to change what the briefs cover.
- `data/latest.json`: the current brief.
- `data/history.jsonl`: one line per run with closing levels. This is the base for volatility and correlation work once enough runs pile up.
- `data/reading_log.jsonl`: articles already shown, so weekday briefs do not repeat them.
- `scripts/compute_flags.py`: decides which moves get flagged, from each item's own history and its comparison group.
- `data/series/*.csv`: running records of operational indicators.
- `scripts/indicators.py`: due list, ingest and summaries for those series.
- `scripts/check_quality.py`: second-source comparison and the data-checks summary.
- `scripts/update_logs.py`: checks `latest.json` and appends to the logs.

## How flags decide
A flat rule such as "8% in a week" treats a steady fund and a volatile chip stock the same. The page instead asks how unusual a move is for that item, using what it has already recorded.

1. **Normal range.** Each run stores every item's moves in `data/history.jsonl`. From the daily moves it estimates a typical daily swing (a standard deviation). Recent days count more (half-life 20 sessions), and any single extreme day is clipped so one crash does not distort the estimate for months.
2. **Starting guess that fades.** Early on there is little history, so the estimate is blended with a starting guess for that type of instrument, such as 2.8% a day for chip stocks and 0.9% for broad funds. The blend is weighted by how many real observations exist: with 15 sessions of history it is roughly half and half, and with 60 the starting guess barely matters. The page states which stage it is in.
3. **Market mood.** If every item of a type has recently been swinging more than its starting guess, a multiplier widens the normal range for that type, so a turbulent month does not flag everything.
4. **Weekly scale.** The weekly normal range is the daily one times the square root of 5. This assumes days are roughly independent, which is only approximately true.
5. **Own z-score.** This week's move divided by the weekly normal range. A value of 3 means three typical swings.
6. **Peer z-score.** The move minus the median of the item's comparison group, divided by how large that gap normally is (also learned from history). Groups are for comparison only. They are not competitors, and an item is never judged against a group it does not resemble.
7. **Group event.** The group's median move divided by how large a group-wide move normally is. When a whole group moves together, one group flag replaces a pile of single flags.
8. **Tiers.** Look into: own z at least 3 and peer z at least 2, or a group event at 3. Keep an eye on: own z at least 2.5 and peer z at least 1.5, or a one-day move above 3.5 times the daily range, or the VIX at or above 25. Items with no comparison group need 0.5 more on the own z-score. At most 8 flags show.
9. **News.** A flag links to a headline or reading piece only when that piece's overlap tags name the same symbol.

Limits: moves in markets are fatter-tailed than this math assumes, so extreme moves happen more often than a bell curve says. Weekly-published series (some freight and price indices) have no daily history, so they rely on the starting guess for now. The thresholds are in `data/watchlist.json` under `flagging` and can be changed there.

## Source tiers and second-source checks

Every price carries the body that issued it (`src`) and a tier: **official** (the issuer's own page), **reported** (a news report quoting the release), or **aggregator** (a compiled quote site). Flagged items, plus a rotating sample of eight other items per run, are checked against one independent second source. `scripts/check_quality.py` compares them: the last price may differ by at most 0.6% (wider for commodities, gas, freight and rates) and the weekly change by at most 1 point (also wider where those markets are noisier). Each flag then shows "second source agrees", "sources disagree" or "one source so far", and the footer keeps a "data checks" summary. The script never fetches anything and never changes a number; it only compares what the run recorded.

## Indicators

Slow operational numbers (TSMC monthly revenue, Korean chip exports, Japanese and global chip equipment billings, global chip sales) are kept in `data/series/*.csv`, one row per period. A restated number is added as a new row, so revisions stay visible. For each series the page shows the latest value, year-on-year change (reported by the source, or computed here when it is not), a sparkline, whether the reported figures reconcile (TSMC's monthly figures must add up to its year-to-date total), and when the next release is due. Once a series has 12 year-on-year readings, today's reading is also compared with its own median and typical spread (median absolute deviation, which a single odd month cannot distort); before that the card shows how much history it has instead of pretending to a range. When an indicator touches a flagged name, it appears under the flag as context. Indicators are not signals and are never combined into a score.

## Spreads and seasonal ranges

Three relationships are computed from prices already on the page: Brent minus WTI, copper to aluminum, and copper to gold. Each is shown against its own recent sessions, so the page learns what is normal for it the same way it does for prices. Indicator series with enough history also show their latest value against the five-year average and range for the same period (the usual way analysts judge whether inventories are tight). That needs about three earlier years on file. Weekly series (rig count, US and EU gas storage) are supported alongside monthly and quarterly ones. A one-off backfill can be done by appending rows to the series CSV.

## Route line (region filter)
Above the Regions board, the eight stops (Oceania, East Asia, Southeast Asia, South Asia, Middle East and Africa, Europe, Americas, Global) sit on a dotted line in follow-the-sun order. Each stop shows the median one-day move of that region's gauges and how many flagged instruments are tagged to it. Picking a stop filters every board whose rows all carry a region (Regions, Positive impact, Central bank policy rates, Currencies against the dollar), shows only that region's climate entry, and marks that region's coverage links under Headlines (the rest are dimmed, not hidden). Reading, the other boards and paging keep working as before. The tag comes from `region` on each item in `data/watchlist.json`; `Broad emerging` shows under Global.

## Reading
Reading is a grid of cards like Headlines and Climate, grouped by topic, with topic chips above. Each card shows the publication, date, linked title, summary and any watchlist tags, and says where a feed cuts off ("partly paywalled" or "teaser only"). All pieces are listed; chips only narrow the view.

## Phones
At 760 px wide or less (phones), the page is shortened without removing anything: each board starts as a header with one preview line (biggest move, flagged count, number listed) and opens with a tap; Alerts starts open. Boards you open stay open on that device. "Open all boards" and the tabs also open boards. Rows are two lines instead of four, pages hold eight rows, swiping a board changes its page, and automatic page flipping starts paused. Reading becomes a compact list of links; "+" shows the summary and tags. Desktop layout, paging and timing are unchanged.

## Add a newsletter
Add an entry under `reading.feeds` in `data/watchlist.json` with its feed address (a Substack feed is `https://<name>.substack.com/feed`) a `group` (Chips, Energy, Metals and minerals, Food and farm, Shipping and logistics, Climate and policy, or China and Asia) and set `enabled` to `true`. The Reading section lists everything the feeds returned, with topic chips to narrow it; nothing is filtered out. Feeds that mix free and paywalled items are included, and the page shows only what the feed itself exposes.

## Limits
Prices come from web search, not a market data feed. They can lag, and some instruments have no free source. Items that could not be retrieved are listed at the bottom of the page. Paywalled newsletters show only what their feed exposes. The page reports data and does not recommend trades.

## Energy and macro groups (added 2026-10-21)
Nuclear and fuel cycle, Carbon markets, Energy startups and new listings, Chemicals and plastics, Central bank policy rates and Currencies against the dollar run as daily groups. Currencies come from the ECB reference rates (fixings, not closes); policy rates carry no price change and show the previous level in the note. Seven reading feeds were added (World Nuclear News, Energy Monitor, Carbon Herald, Climate Home News, Mongabay, CTVC, TechCrunch Climate).

## Page features (2026-10-21)
- **Plum** is the fixed colour scheme; the `?look=` preview is gone.
- **Movers** ranks the biggest moves against what is usual for each kind of instrument (the class priors in `flagging.priors_daily_vol_pct`), with a breadth line (how many up and down). Items dated before the data date are left out.
- **What moves each region** is built from `region_drivers` in the watchlist and responds to the route line.
- **Search** filters every board by symbol, name or region. Navigation is grouped, with the boards of the group in view on a second row.
- A row's detail lists related headlines, reading entries and indicators. Rows whose price is older than the data date say "as of" in the status column.
- Boards no longer rotate by themselves; "play" turns that on and the choice is remembered on the device.
- Reading marks items that are new since the last visit (at least six hours earlier) and has a filter for them.

## Scripted run (no LLM, 2026-11-13)

`.github/workflows/brief.yml` builds the brief on GitHub's servers with `scripts/build_brief.py`, using plain HTTP requests
(stockanalysis.com history tables, Investing.com history tables, ECB rates through the Frankfurter API, FRED, and RSS feeds).
It needs no API key and no tool approvals.

- **Schedule:** 6:54 a.m. Central Monday to Friday, 8:46 a.m. Central Saturday. GitHub cron is UTC, so each run has two entries
  and `scripts/gate.py` lets only the one inside the right Central-time window continue.
- **Dry run first:** until the repository variable `BRIEF_LIVE` is `true`, scheduled runs only write `data/shadow/brief/`
  (`latest.json` and `report.md`). Compare it with the live page, then set the variable and disable the two Claude scheduled tasks.
- **Manual runs:** Actions > Brief > Run workflow. Tick "publish" to update the live page; leave it off for a dry run.
- **Plain text sections:** Reading summaries are feed excerpts. Headlines are stories that two or more outlets cover, matched by
  shared words in their titles. Climate entries are matched to regions by keywords. The summary is a template filled from the numbers.
- **Not covered yet** (carried from the previous brief with an "as of" date): policy rates, the commodity and shipping spots with
  no free page, USDCLP/NGN/SAR, indicators, earnings dates, and per-item commentary.
- `scripts/probe_sources.py` and the "Probe sources" workflow test which sources answer; `scripts/fetch_prices.py` and
  "Shadow prices" save just the price results.

## Price move colours (2026-11-22)

In every board, the 1-day, 1-week and 1-month cells are green when the number is up and red when it is down (flat is dim). The arrow stays as a second cue for colour-blind readers. Colour shows direction only, not good or bad. A tinted tile with bold digits marks a large move for its horizon: 5% in a day, 10% in a week, 20% in a month (0.1, 0.25 and 0.5 points for the 10-year yield). Indicator year-on-year arrows are not coloured, because up is not good or bad there.

## Scheduling fix (2026-12-13)

Cause: GitHub starts scheduled runs at unpredictable times (observed 3 a.m. to 10 p.m. Central, a few hours either side
of the cron time), so the old 06:25-07:45 Central window in `gate.py` blocked all 52 scheduled runs between 13 Nov and
13 Dec; every live brief in that time came from a manual "Run workflow" click.

Now: the workflow is scheduled ten times a day, Monday to Saturday. Each run asks `gate.py` whether a brief has already
been generated today (Central time) and whether it is 6 a.m. or later; the first run that finds "no" builds and
publishes, the rest stop in seconds. Sundays are skipped. `build_brief.py --skip-if-current` ends quietly when the new
data date and edition equal what is already published (a market holiday). Scheduled runs always publish; the old
`BRIEF_LIVE` variable is no longer used. "Run workflow" by hand is optional and also publishes (tick `dry_run` to test).

## More sources in the scripted run (2026-12-13)

- `scripts/fetch_te.py` reads the one-sentence description on Trading Economics pages for aluminium, nickel, iron ore,
  lithium, cobalt, rice, palm oil, urea, wheat, coal, uranium, the Baltic Dry Index, EU carbon, USD/CLP, USD/NGN, USD/SAR
  and the 14 central-bank policy rates. A date more than 3 days off, an unexpected sentence or a price far from the last
  one recorded leaves the item carried and adds a line to `gaps`. Weekly changes are not on these pages and stay empty.
  A policy rate that differs from the last brief is shown with a note; its decision date is not on the page.
- When the investing.com tables are stale or unreadable, `build_brief.py` takes the S&P 500, Nasdaq, Dow, VIX and 10-year
  yield from FRED, and Brent, WTI and Henry Hub as EIA daily spot prices (labelled spot, not futures), only on an exact
  data-date match.
- `src` now names the source actually used on the run instead of keeping the one from the previous brief.
- Still not scripted: JKM, NdPr, SCFI, Drewry DCI, tanker rates, `indicators` (TSMC, Korea exports, SIA, SEAJ, FAO, WASDE,
  EIA and GIE gas storage, rigs, NRC, ICSG), earnings dates and per-item commentary.

## Morning-run fixes (2026-12-15)

- First scheduled run (Mon 14 Dec, 8:13 a.m. Central) published on its own but carried 21 prices: by 8 a.m. Trading Economics
  already shows the next session's quote, and the parser only accepted a page dated on or just before the data date. It now
  also accepts a page dated the next business day and recovers the data-date close from that quote and its stated change
  (1m left to the FRED / own-history fallback; the item note says so).
- investing.com now answers the GitHub runner with HTTP 403, so it can no longer be relied on. Indices come from FRED, futures
  and yields from Trading Economics. Failures are now printed with their reason in the run log (`TE <symbol> ...`).
- FRED values one session old are accepted (the item shows "as of") instead of carrying the previous brief's number.
