# Singapore MRT Ridership Analytics

[![Monthly LTA data pull](https://github.com/yixian3699-maker/sg-mrt-ridership-analytics/actions/workflows/monthly_pull.yml/badge.svg)](https://github.com/yixian3699-maker/sg-mrt-ridership-analytics/actions/workflows/monthly_pull.yml)

**Stack:** Python (pandas, SQLAlchemy, matplotlib) · PostgreSQL · SQL · Docker · pytest · GitHub Actions

**Question:** what can station-level turnstile data show about where Singapore lives,
works and plays?

Pipeline: LTA DataMall → Python ingest and clean → PostgreSQL star schema → SQL
analysis → charts and write-up, with a monthly GitHub Actions pull.

## Findings (June–November 2026, 185 stations)

![Morning vs evening net flow per station](reports/directional_flow_scatter.png)

- **Tap direction separates homes from workplaces.** Comparing taps in with taps
  out at the morning peak ranks every station from residential (Buangkok, where
  87% of morning taps are entries) to job centre (Shenton Way, where 97% are
  exits). **9 in 10 stations reverse direction by the evening peak**, which
  confirms the measure tracks commuting.
- **The outliers fall into three groups.** Most residential stations have
  similar weekday and weekend patterns. The outliers are the CBD and business
  parks (weekend traffic only 0.18–0.29× weekday), the Tuas industrial stretch
  (rush hour 12–14× the midday lull, with weekend traffic still at 0.57–0.84×),
  and leisure destinations (Stadium is 2.2× busier on weekends).
- **The morning direction alone doesn't say what kind of place a station is.** Among
  the 49 stations people arrive at in the morning, 13 are quiet on weekends
  (offices) and 14 are busier on weekends (Orchard, Stadium, Gardens by the Bay).
  Only the weekend measure separates them.
- **The findings hold month to month.** 157 of the 182 stations with data in
  every month (86%) keep the same morning direction group for all six months,
  and 163 (90%) keep the same typology group. No station ever moves between
  residential and job centre. Most changes are stations sitting on a cut-off;
  the larger ones follow polytechnic or MOE calendars (Dover, Stevens) or a step change
  on the Sengkang West LRT in October.

![Range of morning net flow per station across six months](reports/net_flow_stability.png)

Values are each station's average over the six months. Two stations, Bayfront
and Marina Bay, changed station code mid-July 2026 when Circle Line Stage 6
opened; a mapping table merges their old and new codes so every month lines up.

Full write-up, method and caveats: **[reports/finding.md](reports/finding.md)**.

This started from a simpler result: interchange stations carry about 2× the
morning tap-ins of single-line stations (2.03–2.08× in every month). That's
true but obvious, so the analysis went further.

### So what?

- **Rail capacity planners (LTA, SMRT, SBS Transit).** Orchard and Raffles Place
  both take in people in the morning, but Orchard's weekend traffic is 1.17×
  weekday and the CBD's is 0.18–0.29×. The morning direction alone would plan
  them the same way: workplaces need weekday peak capacity, destinations need
  weekend and event capacity.
- **Feeder bus and LRT service planners.** Morning tap-ins on the Sengkang West
  LRT jumped between September and October (Tongkang 5,253 → 19,570, Layar
  11,235 → 27,365) and stayed there in November. Morning net flow otherwise
  barely moves (consecutive-month correlation 0.986–0.998), so a sustained jump
  like this stands out and can prompt a feeder service review. A corridor screen
  for off-peak travel incentives, which flags shifts like this instead of
  silently re-ranking on them, is proposed in **[reports/prd.md](reports/prd.md)**.
- **Planners of services near schools and polytechnics.** Dover's morning
  tap-outs fall from 164,903 in July to 52,976 in September, during Singapore
  Polytechnic's semester break, while Stevens' double between June and July,
  when MOE's mid-year holidays end. Each station follows its own institution's
  calendar, so peak capacity there could follow that calendar instead of one
  fixed weekday timetable.
- **Retail and property site selection.** Little India, Farrer Park and Jalan
  Besar are weekend-heavy (1.2–1.3×) with flat weekday traffic (peak-to-lull
  2.5–2.8), unlike the CBD, whose weekend traffic is under a third of weekday.
  That points all-day, seven-day retail toward the former and weekday-only
  trade toward the latter.

### What's next

- **Replace the hand-picked cut-offs.** Most month-to-month group changes come
  from stations sitting right on ±0.3, 0.5× or 1.0×. A clustering approach, or
  reporting each station's position rather than its group, would be steadier.
- **Validate the net-flow proxy** against independent land-use and population
  data, and check the academic-calendar explanation against a second year
  of calendars once the archive covers one.
- **Find out what changed on the Sengkang West LRT in October 2026**, when
  morning tap-ins at Tongkang nearly quadrupled.
- **Add the three new Circle Line stations** (Keppel, Cantonment, Prince Edward
  Road) to the stability check once they have six full months, and extend it to
  a full year as the monthly pull adds data.

## Quickstart

Needs Docker and Python 3.10+. The raw monthly CSVs are committed, so no LTA key is
needed to reproduce the analysis.

```bash
docker compose up -d                  # Postgres 16; applies sql/schema.sql on first start
cp .env.example .env                  # Windows: copy .env.example .env
python -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/run_pipeline.py            # clean -> load -> station reference -> analyze
```

Charts are written to `reports/`. `python src/run_pipeline.py --dry-run` prints the
steps without running them. The default `.env.example` already matches the compose
database. To reset it from scratch, run `docker compose down -v`.

**Pulling fresh data (optional).** Get a free LTA DataMall account key at
https://datamall.lta.gov.sg/content/datamall/en/request-for-api.html (it arrives by
email), put it in `.env` as `LTA_ACCOUNT_KEY`, then run
`python src/run_pipeline.py --ingest` (add `--date 202611` for a specific month).
LTA only exposes a rolling window of about 3 months, so `--date` only works for
recent months.

### Manual setup (without Docker)

Use your own PostgreSQL, set `DATABASE_URL` in `.env`, then:

```bash
createdb mrt_ridership
psql mrt_ridership -f sql/schema.sql
python src/ingest.py                  # optional, needs LTA_ACCOUNT_KEY (--date 202608 for a specific month)
python src/clean.py                   # clean the raw CSV(s) in data/raw/
python src/load.py                    # load into fact_station_volume
python src/load_station_reference.py  # station names, lines, coordinates -> dim_station, station_line
python src/analyze.py                 # run the queries, write the charts to reports/
```

If your database was created from an older `schema.sql`, run it again before
`analyze.py`. Every statement is `CREATE ... IF NOT EXISTS`, so this only adds the
new `station_code_alias` table. `analyze.py` applies `sql/views.sql` itself.

### Tests and data quality

```bash
pip install -r requirements-dev.txt
pytest                            # unit tests: cleaning, dim_date/holiday logic, ingest (requests mocked)
python src/check_quality.py       # after load.py: checks the warehouse, exits non-zero on failure
```

`pytest` needs no database or network. `check_quality.py` reads `DATABASE_URL` and
checks that every loaded month has rows, volumes are non-negative, every fact
station exists in `dim_station`, hours are 0–23, keys are unique and `dim_date`
covers every day of each loaded month. GitHub Actions runs `pytest` on every push
and pull request (`.github/workflows/ci.yml`).

## Why a monthly pull matters

LTA DataMall's Passenger Volume by Train Stations endpoint only serves recent
months, and older history can't be downloaded later. The workflow in
`.github/workflows/monthly_pull.yml` runs `ingest.py` after LTA's mid-month
refresh and commits the new raw CSV to `data/raw/`. A missed month is lost for
good.

The workflow also runs `clean.py` to validate the file, without committing its
output. If LTA changes the CSV format, the job fails in the same month, not the
next time someone runs the pipeline by hand.

`load.py` also fills `dim_date` with every calendar day covered by the loaded
months, flagged against `data/reference/PublicHolidaysfor<year>.csv` (Singapore
public holidays, including observed days). LTA's feed only gives monthly totals
per day_type, so this is what turns those into per-day averages — it exits
rather than load if a year in the data has no holidays listed, so a missing
year's holiday data doesn't silently get miscounted as weekdays.

## Repo layout

```
data/raw/            untouched source CSVs, one per month (committed as the archive)
data/processed/      cleaned, load-ready files (gitignored, regenerated locally)
data/reference/      LTA station codes (.xls), station footprints (shapefile),
                       and the SG public-holiday list used to populate dim_date
sql/schema.sql       star schema: dim_station, station_line, dim_date, fact tables,
                       station_code_alias (retired -> current station codes)
sql/views.sql        station_volume (ridership under current codes) and
                       station_month_profile (both measures per station per month)
sql/queries/         analysis queries, numbered in the order they were written
                       01-03  exploration
                       04-05  interchange vs single-line
                       06     morning/evening directional flow
                       07     station typology (peakiness, weekend share)
                       08-10  month-by-month summary, stability, correlations
                       11     six-month average per station (used by the charts)
                       12     month-by-month detail for stations that changed group
src/ingest.py        pulls data from LTA DataMall
src/clean.py         cleaning and validation
src/load.py          loads ridership into PostgreSQL
src/load_station_reference.py   station names, lines and coordinates
src/analyze.py       runs the queries and writes the charts
src/run_pipeline.py  runs clean -> load -> reference -> analyze in one command
docker-compose.yml   local Postgres 16 that applies sql/schema.sql on first start
reports/             write-up and charts
reports/prd.md       one-page product proposal: corridor screening for off-peak travel incentives
```

## Data source

Land Transport Authority, DataMall: Passenger Volume by Train Stations, Train
Station Codes and Chinese Names, and Train Station (shapefile).
https://datamall.lta.gov.sg/content/datamall/en/dynamic-data.html

Used under the [Singapore Open Data Licence v1.0](https://data.gov.sg/open-data-licence),
which LTA's [DataMall API terms](https://datamall.lta.gov.sg/content/datamall/en/api-terms-of-service.html)
apply to its datasets. The ridership data is aggregated by station, hour and
day type, so it contains no personal or card-level data; neither does
anything this project derives from it.
