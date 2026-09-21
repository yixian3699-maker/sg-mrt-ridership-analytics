# Resume bullets (three angles, one project)

Per PLANNING.md Section 5 — same project, different emphasis depending on the role.
Swap the whole block in or out; don't mix them on one resume.

## Data Analyst / Data Analytics

- Analysed 1 month (August 2026) of Singapore MRT ridership data (SQL, Python, pandas)
  across 185 stations, identifying that interchange stations see 2.07x higher weekday
  morning (7-9am) tap-in volume than single-line stations
- Queried a PostgreSQL database of station-level tap-in/tap-out volumes to surface
  weekday vs weekend and peak vs off-peak demand patterns across the network
- Built a chart-based summary translating raw ridership data into one actionable
  finding on interchange-station crowding

## Data Engineer

- Built an automated ETL pipeline (Python, PostgreSQL, GitHub Actions) ingesting
  monthly LTA DataMall ridership data on a cron schedule, handling the API's 5-minute
  download-link expiry and rolling ~3-month data window
- Designed a normalised station/date star schema (dimension + fact tables) to support
  repeatable monthly loads without manual intervention
- Added error handling and an automated raw + cleaned data archive so the pipeline
  fails loudly (not silently) on API outages or upstream CSV format changes

## Product Manager (data-oriented)

- Analysed MRT ridership data to identify a 2-3x weekday-peak crowding gap at
  interchange stations, then wrote a one-page PRD proposing a peak-avoidance nudge
  feature for interchange commuters, with success metrics and a RICE-based
  prioritisation call
- Translated a raw dataset into a scoped, data-backed product recommendation,
  including problem statement, target user, and measurable outcome

---

**Note:** these are drafted from `reports/finding.md`'s numbers as a starting point.
Read each one out loud before using it — you should be able to defend every number and
every word choice if asked to expand on it in an interview.
