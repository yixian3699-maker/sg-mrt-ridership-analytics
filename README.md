# Singapore MRT Ridership Analytics

**Question:** How does MRT ridership vary by station, time, and day of week, and what does
that tell us about demand patterns across the network?

Data pipeline: LTA DataMall → clean → PostgreSQL → SQL analysis → findings.

## Status

- [x] Repo scaffolded
- [x] Ingestion working end to end for one month
- [x] Data cleaned and loaded into PostgreSQL
- [x] First finding written up

## Setup

1. **Get an LTA DataMall account key**
   Register at https://datamall.lta.gov.sg/content/datamall/en/request-for-api.html
   (free, takes a few minutes, key arrives by email).

2. **Install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL**
   Create a local database, e.g.:
   ```bash
   createdb mrt_ridership
   psql mrt_ridership -f sql/schema.sql
   ```

4. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your LTA account key and database URL:
   ```bash
   cp .env.example .env
   ```

## Usage

```bash
# Pull the latest available month of passenger volume data
python src/ingest.py

# Pull a specific month (LTA only exposes a rolling ~3 month window)
python src/ingest.py --date 202508

# Clean the raw CSV(s) sitting in data/raw/
python src/clean.py

# Load cleaned data into PostgreSQL
python src/load.py

# Run the analysis queries and generate the headline chart
python src/analyze.py
```

See [reports/finding.md](reports/finding.md) for the write-up.

## Why a monthly pull matters

LTA DataMall's Passenger Volume by Train Stations endpoint only exposes a rolling window of
recent months. There is no way to backfill years of history through the live API. The
`.github/workflows/monthly_pull.yml` workflow runs `ingest.py` automatically after LTA's
mid-month data refresh and commits the new CSV into `data/raw/`, so every month gets
archived in git history before it falls out of the API's window. Skipping a month here
means that month's data is gone for good, so this job matters more than it looks.

## Repo layout

```
data/raw/          untouched source CSVs, one per pulled month, never edited
data/processed/    cleaned, load-ready files
sql/schema.sql     table definitions
sql/queries/       saved analysis queries
src/ingest.py      pulls data from LTA DataMall
src/clean.py       cleaning and standardisation
src/load.py        loads into PostgreSQL
src/analyze.py     runs analysis queries, generates the headline chart
notebooks/         exploratory analysis
dashboard/         Power BI file or dashboard app (later)
reports/           chart + written finding
```

## Data source

Land Transport Authority. DataMall — Passenger Volume by Train Stations.
https://datamall.lta.gov.sg/content/datamall/en/dynamic-data.html
