# Singapore MRT Ridership Analytics

[![Monthly LTA data pull](https://github.com/yixian3699-maker/sg-mrt-ridership-analytics/actions/workflows/monthly_pull.yml/badge.svg)](https://github.com/yixian3699-maker/sg-mrt-ridership-analytics/actions/workflows/monthly_pull.yml)

**Stack:** Python (pandas, SQLAlchemy) · PostgreSQL · SQL · GitHub Actions · Power BI

**Question:** what can station-level turnstile data show about where Singapore lives,
works and plays?

Pipeline: LTA DataMall → Python ingest and clean → PostgreSQL star schema → SQL
analysis → charts and write-up, with a monthly GitHub Actions pull and a Power BI
dashboard.

## Findings (August 2026, 185 stations)

![Morning vs evening net flow per station](reports/directional_flow_scatter.png)

- **Tap direction separates homes from workplaces.** Comparing taps in with taps
  out at the morning peak ranks every station from residential (Buangkok, where
  87% of morning taps are entries) to job centre (Shenton Way, where 97% are
  exits). **9 in 10 stations reverse direction by the evening peak**, which
  confirms the measure tracks commuting.
- **The outliers fall into three groups.** Most residential stations have
  similar weekday and weekend patterns. The outliers are the CBD and business
  parks (weekend traffic only 0.2–0.3× weekday), the Tuas industrial stretch
  (rush hour 12–15× the midday lull, with weekend traffic still at 0.6–0.9×),
  and leisure destinations (Stadium is 2.9× busier on weekends).
- **The morning direction alone doesn't say what kind of place a station is.** Among
  the 52 stations people arrive at in the morning, 16 are quiet on weekends
  (offices) and 15 are busier on weekends (Orchard, Stadium, Gardens by the Bay).
  Only the weekend measure separates them.

Full write-up, method and caveats: **[reports/finding.md](reports/finding.md)**.

This started from a simpler result: interchange stations carry 2.07× the morning
tap-ins of single-line stations. That's true but obvious, so the analysis went
further. A Power BI dashboard of the early views (interchange comparison, hourly
pattern, station map, busiest stations) is exported to
[reports/mrt_ridership_analysis.pdf](reports/mrt_ridership_analysis.pdf).

### What's next

June and July 2026 are now loaded alongside August (`fact_station_volume`), with
`dim_date` populated so per-day averages use the real weekday/weekend+holiday
count for each month instead of a hardcoded one. The findings above are still
August-only: extending them to three months means first accounting for a
mid-July station renumbering (part of the Circle Line Stage 6 opening), then
checking whether each station keeps its typology group and net-flow direction
from month to month. Also planned: validating the net-flow proxy against
independent land-use/population data, and replacing the hand-picked typology
cut-offs with a clustering approach.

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
sql/schema.sql       star schema: dim_station, station_line, dim_date, fact tables
sql/queries/         analysis queries, numbered in the order they were written
                       01-03  exploration
                       04-05  interchange vs single-line
                       06     morning/evening directional flow
                       07     station typology (peakiness, weekend share)
src/ingest.py        pulls data from LTA DataMall
src/clean.py         cleaning and validation
src/load.py          loads ridership into PostgreSQL
src/load_station_reference.py   station names, lines and coordinates
src/analyze.py       runs the queries and writes the charts
src/run_pipeline.py  runs clean -> load -> reference -> analyze in one command
docker-compose.yml   local Postgres 16 that applies sql/schema.sql on first start
dashboard/           Power BI working file (.pbix, gitignored)
reports/             write-up, charts, dashboard PDF snapshot
```

## Data source

Land Transport Authority, DataMall: Passenger Volume by Train Stations, Train
Station Codes and Chinese Names, and Train Station (shapefile).
https://datamall.lta.gov.sg/content/datamall/en/dynamic-data.html
