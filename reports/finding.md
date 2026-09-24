# Where Singapore lives, works and plays, read from MRT turnstile taps

**Data:** LTA DataMall, Passenger Volume by Train Stations, August 2026. There are
185 stations (147 MRT, 38 LRT) and 7,379 station-hour rows, split into weekday and
weekend/holiday. Every number below comes from the queries in [`sql/queries/`](../sql/queries/),
and [`src/analyze.py`](../src/analyze.py) generates every chart.

## Summary

- **Direction:** the balance of taps in versus taps out in the morning peak
  separates homes from workplaces. **9 in 10 stations reverse direction by the
  evening peak**, which confirms that the measure tracks commuting.
- **Shape:** comparing the rush-hour peak with the midday lull, and weekends with
  weekdays, shows three kinds of outlier: CBD and business-park offices, the Tuas
  industrial stretch, and weekend leisure destinations. Most residential
  stations sit together in the middle.
- **Combined:** where people go in the morning says almost nothing about weekends
  (correlation −0.05). "People arrive here in the morning" covers both offices
  and destinations such as Orchard and Stadium. Only the weekend measure tells
  them apart.

## 1. Direction: where people live and where they work

For each station, for the weekday morning peak (hours 7–9) and the evening peak
(hours 17–19):

```
net flow = (tap_out − tap_in) / (tap_out + tap_in)
```

A value of +1 means everyone is arriving and −1 means everyone is leaving.
Dividing by the total volume means a small station and a large one can be
compared directly.
([`06_directional_flow.sql`](../sql/queries/06_directional_flow.sql))

![Morning vs evening net flow per station](directional_flow_scatter.png)

**Checking the measure.** A commuter station should reverse direction: people
arrive at an office in the morning and leave it in the evening. 166 of 185
stations do reverse (90%), and morning and evening flow have a correlation of
−0.87. This check is what justifies calling a station residential or a job centre
from tap data alone.

**The ends of the scale.**
- **Job centres.** At Shenton Way (+0.94), Downtown, Labrador Park and Raffles
  Place (all +0.93), about 97% of morning taps are exits. one-north (+0.88) and
  Expo (+0.90) belong to the same group.
- **Residential.** At Buangkok (−0.73), Hume and Bedok Reservoir, 84–87% of
  morning taps are entries. Many Sengkang, Punggol and Bukit Panjang LRT stops
  also fall at this end.
- **Groups.** With a cut-off of ±0.3, 66 stations are residential, 67 mixed and
  52 job centres.

**Stations that don't reverse are more interesting.** A handful of stations have
people *arriving* at both peaks: Gardens by the Bay (+0.73 in the morning and
+0.35 in the evening), Stadium, Somerset, Bayfront, City Hall, Orchard, Esplanade
and Clarke Quay. These are destinations. People come in the morning for work and
again in the evening for leisure.

## 2. Shape: commuter, industrial and leisure stations

Two measures per station ([`07_station_typology.sql`](../sql/queries/07_station_typology.sql)):

- **Peak-to-lull ratio:** the busiest weekday hour divided by the quietest, over
  hours 7–20. A 4 means the rush-hour peak is 4× the midday lull. Leaving out the
  late-night hours means a nearly empty 1am hour can't distort the ratio.
- **Weekend-to-weekday ratio:** average *daily* traffic on weekends divided by
  average daily traffic on weekdays. LTA publishes monthly totals, and August 2026
  had 20 weekdays against 11 weekend and holiday days. Comparing the raw totals
  would make every station look about twice as weekday-heavy as it really is.

![Weekday peakiness vs weekend share per station](station_typology_scatter.png)

**Residential stations are the typical case.** Tampines, Woodlands, Punggol,
Sengkang, Ang Mo Kio and Bedok all sit close together, with a peak-to-lull ratio
of 3.2–3.7 and weekend traffic of 0.77–0.90× weekday. That matches the network
median (3.7 and 0.76). The outliers are what distinguish one kind of station from
another:

- **CBD and business parks:** Downtown, Shenton Way, Telok Ayer, Raffles Place,
  one-north and Labrador Park have weekend traffic of only **0.19–0.31×** weekday.
- **The Tuas industrial stretch** has the sharpest peaks in the network. Joo
  Koon, Gul Circle, Tuas Crescent and Tuas West Road peak at **12–15×** their
  midday lull. Unlike the CBD, their weekend traffic holds at **0.57–0.86×**,
  which suggests weekend and shift work rather than office hours.
- **Weekend destinations:** 30 stations are busier on weekends than weekdays.
  The strongest are Stadium (**2.9×**), Gardens by the Bay (2.1×), Tanjong Rhu,
  Marina South Pier (the ferry terminal) and Bayfront.
- **Little India, Farrer Park and Jalan Besar** are weekend-heavy (1.2–1.3×), and
  their weekday traffic is *flat* (peak-to-lull ratio 2.4–2.7). They look like a
  neighbourhood people spend the day in, not one they commute through.
- **Changi Airport** is the flattest station in the network (1.8×), since flights
  run all day.
- **Orchard**, at 1.18× on weekends, is less weekend-heavy than its reputation
  suggests.

## 3. Combining the two measures

Morning direction and weekend share are almost uncorrelated (−0.05), so each
measure adds something the other doesn't. The clearest example is the 52
**job-centre** stations from section 1. Their weekend share ranges from 0.19×
(Downtown) to 2.9× (Stadium):

| Among the 52 stations people arrive at in the morning | Stations | Examples |
|---|---|---|
| Quiet on weekends (under 0.5×): **workplaces** | 16 | Downtown, Shenton Way, Raffles Place, Tanjong Pagar, one-north, Labrador Park, Kent Ridge |
| Busier on weekends (over 1.0×): **destinations** | 15 | Stadium, Gardens by the Bay, City Hall, Orchard, Bugis, HarbourFront, Esplanade, Changi Airport |

Section 1 on its own would put Orchard and Raffles Place in the same group.
Adding the weekend measure separates them. For capacity planning they need
different treatment: workplaces need weekday peak capacity, while destinations
need weekend and event capacity.

## Where this started

The first finding in this project was that interchange stations carry **2.07×**
the weekday morning tap-ins of single-line stations (48,248 vs 23,300 per
station). That's true, but any regular commuter already knows it, so it
became the starting point rather than the result. The query and chart are kept in
[`04_interchange_vs_single.sql`](../sql/queries/04_interchange_vs_single.sql),
[`05_hourly_by_station_type.sql`](../sql/queries/05_hourly_by_station_type.sql) and
[`weekday_hourly_tap_in.png`](weekday_hourly_tap_in.png).

## Caveats

- **One month of data.** All of this is August 2026. The automated monthly pull
  will show whether the patterns hold across months.
- **Direction is inferred, not traced.** Net flow shows the overall balance of
  taps at each station, not individual trips. LTA's origin-destination data would
  show where trips actually start and end.
- **Transfers are invisible.** Changing lines inside an interchange produces no
  tap, so interchanges only show people entering and leaving the station.
- **Day counts are hardcoded** for August 2026 (20 weekdays, and 11 weekend and
  holiday days including the National Day holiday on Monday 10 August). They need
  to come from a populated `dim_date` table before a second month is loaded.
- **New stations.** Keppel, Cantonment and the other Circle Line Stage 6 stations
  opened on 12 July 2026, so August was their first full month. Their numbers,
  including Keppel's unusual "leaving at both peaks" pattern, may not reflect
  settled travel habits yet.
- **LRT stations** are included in all counts, but some have very small volumes
  (Teck Lee peaks at 617 taps an hour), so they're shown on the charts but not
  labelled.
- **Hour buckets.** LTA's `hour` field is the start of each one-hour bucket.
  "Hours 7–9" covers 7:00–9:59.
