# Where Singapore lives, works and plays, read from MRT turnstile taps

**Data:** LTA DataMall, Passenger Volume by Train Stations, **June to November 2026**
(six months, 44,225 station-hour rows), split into weekday and weekend/holiday.
There are 185 stations (147 MRT, 38 LRT): 182 with data in every month, plus
Keppel, Cantonment and Prince Edward Road, which opened on 12 July 2026. Every
number below comes from the queries in [`sql/queries/`](../sql/queries/), and
[`src/analyze.py`](../src/analyze.py) generates every chart.

Unless a month is named, a station's value is the **average of its six monthly
values** ([`11_six_month_profile.sql`](../sql/queries/11_six_month_profile.sql)).
For the three new stations it's the average of August to November, since July
was a part-month for them.

## Summary

- **Direction:** the balance of taps in versus taps out in the morning peak
  separates homes from workplaces. **9 in 10 stations reverse direction by the
  evening peak**, which confirms that the measure tracks commuting.
- **Shape:** comparing the rush-hour peak with the midday lull, and weekends with
  weekdays, shows three kinds of outlier: CBD and business-park offices, the Tuas
  industrial stretch, and weekend leisure destinations. Most residential
  stations sit together in the middle.
- **Combined:** where people go in the morning says almost nothing about weekends
  (correlation −0.08). "People arrive here in the morning" covers both offices
  and destinations such as Orchard and Stadium. Only the weekend measure tells
  them apart.
- **Stability:** the findings hold in every month. **157 of 182 stations (86%)
  keep the same morning direction group all six months**, and no station ever
  moves between residential and job centre. The ones that change group sit near
  the ±0.3 cut-offs, or follow an academic calendar (polytechnic or MOE).

## 1. Direction: where people live and where they work

For each station, for the weekday morning peak (hours 7–9) and the evening peak
(hours 17–19):

```
net flow = (tap_out − tap_in) / (tap_out + tap_in)
```

A value of +1 means everyone is arriving and −1 means everyone is leaving.
Dividing by the total volume means a small station and a large one can be
compared directly.
([`06_directional_flow.sql`](../sql/queries/06_directional_flow.sql) for one
month at a time.)

![Morning vs evening net flow per station](directional_flow_scatter.png)

**Checking the measure.** A commuter station should reverse direction: people
arrive at an office in the morning and leave it in the evening. On the six-month
averages, 169 of 185 stations do reverse (91%), and morning and evening flow
have a correlation of −0.89. Month by month, the share that reverses stays
between 89.7% and 93.5%. This check is what justifies calling a station
residential or a job centre from tap data alone.

**The ends of the scale.**
- **Job centres.** At Shenton Way (+0.94), Downtown, Labrador Park and Raffles
  Place (+0.92 to +0.93), about 96–97% of morning taps are exits. Expo (+0.90)
  and one-north (+0.89) belong to the same group.
- **Residential.** At Buangkok (−0.74), Hume and Bedok Reservoir (both −0.70),
  85–87% of morning taps are entries. Keat Hong, South View, Rumbia, Segar and
  Bakau, LRT stops in Bukit Panjang and Sengkang, sit at the same end.
- **Groups.** With a cut-off of ±0.3, 72 stations are residential, 64 mixed and
  49 job centres. In single months the counts stay within 66–79, 56–67 and
  48–52.

**Stations off the flip line are more interesting.** Only Gardens by the Bay
(+0.75 in the morning and +0.32 in the evening) and Stadium (+0.45 and +0.15)
clearly have people *arriving* at both peaks. A wider group of central stations
take in far more people in the morning than leave in the evening: Somerset
(+0.57 in the morning, −0.02 in the evening), Bayfront, Orchard, City Hall,
Esplanade, Promenade, Clarke Quay, Maxwell and Bugis. These are destinations.
People come in the morning for work and again in the evening for leisure, which
cancels most of the evening exodus.

Keppel, one of the new Circle Line stations, is the odd one out: people *leave*
at both peaks (−0.19 and −0.31). It's also tiny, at 8,000–10,000 taps a month
from August to November, so a handful of regular trips can set its direction.

## 2. Shape: commuter, industrial and leisure stations

Two measures per station ([`07_station_typology.sql`](../sql/queries/07_station_typology.sql)):

- **Peak-to-lull ratio:** the busiest weekday hour divided by the quietest, over
  hours 7–20. A 4 means the rush-hour peak is 4× the midday lull. Leaving out the
  late-night hours means a nearly empty 1am hour can't distort the ratio.
- **Weekend-to-weekday ratio:** average *daily* traffic on weekends divided by
  average daily traffic on weekdays. LTA publishes monthly totals, so each
  month's totals are divided by its own count of weekdays and of weekend and
  holiday days from `dim_date` (for example 20 and 11 in August, which had the
  National Day holiday, against 22 and 8 in September). Comparing the raw totals
  would make every station look about twice as weekday-heavy as it really is.

![Weekday peakiness vs weekend share per station](station_typology_scatter.png)

**Residential stations are the typical case.** Tampines, Woodlands, Punggol,
Sengkang, Ang Mo Kio and Bedok all sit close together, with a peak-to-lull ratio
of 3.1–3.6 and weekend traffic of 0.78–0.89× weekday. That matches the network
median (3.6 and 0.77). The outliers are what distinguish one kind of station from
another:

- **CBD and business parks:** Downtown, Labrador Park, one-north, Shenton Way,
  Telok Ayer, Raffles Place and Kent Ridge have weekend traffic of only
  **0.18–0.29×** weekday.
- **The Tuas industrial stretch** has the sharpest peaks in the network. Tuas
  West Road, Joo Koon, Gul Circle and Tuas Crescent peak at **12–14×** their
  midday lull. Unlike the CBD, their weekend traffic holds at **0.57–0.84×**,
  which suggests weekend and shift work rather than office hours.
- **Weekend destinations:** 26 stations are busier on weekends than weekdays.
  The strongest MRT stations are Stadium (**2.2×**), Gardens by the Bay (2.0×), Marina South
  Pier (the ferry terminal, 1.7×), Bayfront and Tanjong Rhu. Stadium is also the
  least steady: its monthly figure ranges from 1.45× to 2.96×, presumably with
  the events calendar.
- **Little India, Farrer Park and Jalan Besar** are weekend-heavy (1.2–1.3×), and
  their weekday traffic is *flat* (peak-to-lull ratio 2.5–2.8). They look like a
  neighbourhood people spend the day in, not one they commute through.
- **Changi Airport** is the flattest station in the network (1.8×), since flights
  run all day.
- **Orchard**, at 1.17× on weekends, is less weekend-heavy than its reputation
  suggests.

## 3. Combining the two measures

Morning direction and weekend share are almost uncorrelated (−0.08 on the
six-month averages, between −0.05 and −0.12 in each month), so each measure adds
something the other doesn't. The clearest example is the 49 **job-centre**
stations from section 1. Their weekend share ranges from 0.18× (Downtown) to
2.2× (Stadium):

| Among the 49 stations people arrive at in the morning | Stations | Examples |
|---|---|---|
| Quiet on weekends (under 0.5×): **workplaces** | 13 | Downtown, Labrador Park, one-north, Shenton Way, Raffles Place, Kent Ridge, Tanjong Pagar |
| Busier on weekends (over 1.0×): **destinations** | 14 | Stadium, Gardens by the Bay, Bayfront, City Hall, Esplanade, Changi Airport, Orchard, HarbourFront |

Section 1 on its own would put Orchard and Raffles Place in the same group.
Adding the weekend measure separates them. For capacity planning they need
different treatment: workplaces need weekday peak capacity, while destinations
need weekend and event capacity.

## 4. Stability: do stations keep their group from month to month?

The first version of this analysis used August 2026 alone. With six months, each
station gets a group per month on both measures
([`station_month_profile`](../sql/views.sql)), and
[`09_profile_stability.sql`](../sql/queries/09_profile_stability.sql) checks
whether it stays the same. The groups are:

- **Direction:** morning net flow below −0.3 is residential, above +0.3 is a job
  centre, and anything between is mixed (the cut-offs from section 1).
- **Typology:** weekend share under 0.5× is weekday-only and over 1.0× is
  weekend-heavy (the cut-offs from section 3). Of the rest, a peak-to-lull ratio
  above 10 is sharp-peaked, and everything else is everyday. The 10 sits in the
  gap between Tuas Link (8.3 on average) and Tuas West Road (12.0), so it picks
  out the four Tuas stations in every month.

The 182 stations with data in all six months are compared. The three new
Circle Line stations are left out because July was a part-month for them.

![Range of morning net flow per station across six months](net_flow_stability.png)

| Kept the same group in all six months | Stations | Share |
|---|---|---|
| Direction group | 157 of 182 | **86%** |
| Typology group | 163 of 182 | **90%** |
| Both | 142 of 182 | **78%** |

**A station's value barely moves from one month to the next.** Across
consecutive months the correlation of morning net flow is 0.986–0.998, and of
evening net flow 0.983–0.998
([`10_month_to_month_correlation.sql`](../sql/queries/10_month_to_month_correlation.sql)).
Weekend share is noisier, at 0.907–0.953. Between any two consecutive months,
92–99% of stations keep their direction group and 93–97% keep their typology
group. The network-wide numbers hold too
([`08_monthly_summary.sql`](../sql/queries/08_monthly_summary.sql)): the
morning-evening correlation is between −0.87 and −0.91 in every month, and the
four Tuas stations are the only sharp-peaked ones in every month.

**No station swaps residential for job centre.** All 25 changes of direction
group are moves into or out of "mixed". In 21 of the 25, the station's six-month
average is within 0.1 of a cut-off, so a small monthly wobble carries it across.
The typology changes look the same: 13 of the 19 stations that change typology
group average within 0.05 of the 0.5× or 1.0× cut-off (Chinatown at 1.00×,
Bendemeer and Outram Park at 0.50×, Bugis at 1.01×). Hard cut-offs exaggerate
small changes, so a station's group is less reliable than its position on the
scale.

**The larger changes have three plausible causes**
([`12_direction_change_drilldown.sql`](../sql/queries/12_direction_change_drilldown.sql)).
All three are inferred from the timing; the tap data can't confirm them.

- **Academic calendars: two different ones.** In each case below, morning
  tap-ins stay level and only the morning tap-outs (arrivals) move.
  - **Polytechnic calendar (low in June and September).** Dover, next to
    Singapore Polytechnic, gets 164,903 morning tap-outs in July but 68,037 in
    June and 52,976 in September. That matches SP's calendar: a vacation from
    6 to 28 June, and the semester break from 5 September to 18 October, which
    covers all of September and half of October (October: 102,373). Yio Chu
    Kang, one of the stations serving Nanyang Polytechnic, is lowest in September
    (151,741 against 243,028 in July); NYP's break ran from 7 September to
    18 October. MOE's September holiday is only one week (5 to 13 September)
    and can't explain a drop this large. Teck Whye LRT follows the same
    June/September pattern (11,467 and 15,624 against about 37,000 to 41,500
    in other months); it isn't high in November, so it isn't the MOE pattern,
    but this data doesn't show which institution drives it.
  - **MOE school calendar (low in June and November).** Tan Kah Kee (next to
    Hwa Chong Institution and Nanyang Girls' High), Stevens and Katong Park
    are lowest in June and November, matching MOE's mid-year holidays
    (30 May to 28 June) and the end of the school year (20 November). Stevens
    (Downtown Line) goes from 13,344 morning tap-outs in June to 26,405 in July
    and back to 13,163 in November; Katong Park from 8,853 to 16,367 and back
    to 9,542; Tan Kah Kee from 23,132 to 62,035 and back to 26,764. This
    moves Stevens and Katong Park between residential and mixed, and Tan Kah
    Kee between job centre and mixed.

  Calendars: [SP](https://www.sp.edu.sg/student-services/academic-calendar),
  [NYP](https://www.nyp.edu.sg/student/study/academic-calendar),
  [MOE](https://www.moe.gov.sg/news/press-releases/20250730-school-terms-and-holidays-for-2026)
  (AY2026).
- **A step change on the Sengkang West LRT in October.** Between September and
  October, morning tap-ins went from 5,253 to 19,570 at Tongkang, from 11,235 to
  27,365 at Layar and from 3,166 to 10,742 at Renjong, and stayed at the new
  level in November. Tongkang and Layar became residential. Renjong dropped from
  job centre to mixed, because the new departures outweighed a much smaller rise
  in arrivals (6,976 to 8,293). Newly completed
  flats being occupied, or a change to feeder buses, would both fit. The data
  can't say which.
- **Small LRT stops.** LRT stations are 38 of the 182 but 11 of the 25 direction
  changes. 71% of LRT stops keep their direction group, against 90% of MRT
  stations. At a few thousand taps a month, a small shift in trips moves the
  ratio a lot.

**The renumbered stations didn't move.** Bayfront and Marina Bay changed codes
when Circle Line Stage 6 opened (below). Once mapped, Bayfront's morning net flow
stays at +0.57 to +0.59 in every month and Marina Bay's at +0.84 to +0.86, so
the opening didn't change what kind of station either one is.

**The new stations are still settling.** From August to November, weekend share
fell from 1.16× to 0.78× at Keppel, 1.01× to 0.88× at Cantonment and 0.55× to
0.45× at Prince Edward Road. That fits weekend visitors coming to try a new line
and then dropping off. They should be added to the stability check once they
have six full months.

## Handling the station renumbering

LTA files ridership under the station code in use that month. When Circle Line
Stage 6 opened on 12 July 2026, the Circle Line Extension was folded into the
Circle Line. Two existing stations changed code:

| Station | Until 11 July 2026 | From 12 July 2026 |
|---|---|---|
| Bayfront | `CE1/DT16` | `CC34/DT16` |
| Marina Bay | `NS27/CE2/TE20` | `NS27/CC33/TE20` |

June uses the old codes, August onwards the new ones, and July has *both*, each
covering part of the month. Without a fix, June would have no Bayfront or
Marina Bay, and July would split each of them into two half-stations. The old
codes also only had placeholder entries in `dim_station`, with no name or line,
so they dropped out of every query that joins on station details.

The fix is a mapping table, `station_code_alias` in
[`sql/schema.sql`](../sql/schema.sql), and a view, `station_volume` in
[`sql/views.sql`](../sql/views.sql), which adds rows filed under a retired code
to the current code. Every query reads from the view, so July's two halves add
up to one month per station. The raw table is left exactly as LTA published it.
Comparing raw station-code lists month by month showed no other changes: the
only new codes are the three new stations (CC30–CC32) and the two renamed ones.

## Where this started

The first finding in this project was that interchange stations carry about
**2×** the weekday morning tap-ins of single-line stations. The ratio is between
2.03× and 2.08× in every month (48,248 vs 23,300 in August). That's true, but
any regular commuter already knows it, so it became the starting point rather
than the result. The query and chart are kept in
[`04_interchange_vs_single.sql`](../sql/queries/04_interchange_vs_single.sql),
[`05_hourly_by_station_type.sql`](../sql/queries/05_hourly_by_station_type.sql) and
[`weekday_hourly_tap_in.png`](weekday_hourly_tap_in.png) (latest month).

## Caveats

- **Six months, one half-year.** June to November covers school terms and
  holidays but not Chinese New Year or the year-end peak. The monthly pull will
  show whether the patterns hold over a full year.
- **Averages of monthly ratios.** The six-month values average each month's
  ratio, so every month counts equally whatever its volume.
- **The cut-offs are hand-picked.** ±0.3, 0.5×, 1.0× and 10× are round numbers,
  not fitted ones. Section 4 shows most group changes come from stations sitting
  on a cut-off, so group counts are less reliable than the underlying values.
- **Direction is inferred, not traced.** Net flow shows the overall balance of
  taps at each station, not individual trips. LTA's origin-destination data would
  show where trips actually start and end.
- **Transfers are invisible.** Changing lines inside an interchange produces no
  tap, so interchanges only show people entering and leaving the station.
- **The causes of month-to-month changes are inferred.** Published polytechnic
  and MOE calendars fit the timing closely, and new housing may explain
  Sengkang West, but tap data can't show who is travelling or why.
- **New stations.** Keppel, Cantonment and Prince Edward Road have four full
  months, and their weekend share was still falling in November.
- **LRT stations** are included in all counts, but some have very small volumes
  (Teck Lee's busiest weekday hour totals at most 763 taps across a whole month),
  so they're shown on the charts but not labelled.
- **Hour buckets.** LTA's `hour` field is the start of each one-hour bucket.
  "Hours 7–9" covers 7:00–9:59.
