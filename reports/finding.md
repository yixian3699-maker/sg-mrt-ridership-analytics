# Finding: interchange stations carry a disproportionate share of peak-hour ridership

**Data:** August 2026 Passenger Volume by Train Stations (LTA DataMall), 185 stations,
7,379 station-hour records, loaded into PostgreSQL and queried with
[`sql/queries/04_interchange_vs_single.sql`](../sql/queries/04_interchange_vs_single.sql) and
[`sql/queries/05_hourly_by_station_type.sql`](../sql/queries/05_hourly_by_station_type.sql).

**Finding:** Interchange stations see **2.07x higher weekday morning (7-9am) tap-in volume**
than single-line stations — an average of 48,248 taps per station vs 23,300. Across the full
day the gap is even wider: interchange stations average 60,828 combined taps vs 18,282 for
single-line stations (3.3x).

![Weekday tap-in volume by hour, interchange vs single-line stations](weekday_hourly_tap_in.png)

The hourly breakdown shows this isn't just a bigger version of the same curve — interchange
stations have a visibly sharper PM peak (18:00) than AM, suggesting they absorb both the
morning commute into the CBD and an evening transfer/distribution load that single-line
stations don't see to the same degree.

**Why it matters:** if crowding mitigation or capacity planning is being prioritised by
station, interchange stations are the natural first targets — they carry a disproportionate
share of both AM and PM peak load relative to their numbers (interchanges are a minority of
the network's 185 stations).

**Caveat:** this is one month of data (August 2026), and interchange status comes from
`dim_station.is_interchange`, which is itself still derived from `station_code` containing `/`
rather than an independently verified transfer-station list.
Worth re-running once a few more months have loaded to confirm the pattern holds.
