# PRD: Corridor screening for off-peak travel incentives

**Status:** prototype proposal based on public data only. Assumptions about LTA's internal process are marked as open questions.

## 1. Problem

Since 27 December 2025, LTA has offered free morning off-peak rail rides (before 7.30am and 9.00am to 9.45am on weekdays) at 6 North East Line (NEL) stations from Punggol Coast to Kovan and at all Sengkang-Punggol LRT (SPLRT) stations, alongside enhanced Travel Smart Journeys (TSJ) bus rebates. LTA reported in March 2026 that about 8% of NEL commuters shifted out of the 7.30am to 9.00am peak, and that it will keep monitoring and refining these incentives.

If LTA considers extending a similar scheme to another corridor, planners need a consistent way to compare corridors month after month. This PRD proposes a screening view built from LTA DataMall's public station-level data.

**Open question:** how LTA screens corridors today. If an internal tool already does this with richer data, this proposal is mainly a benchmark, not a new product.

## 2. Users

- **Primary:** LTA planning and policy officers who review demand-management measures.
- **Secondary:** Public Transport Council (PTC) officers, who regulate fares, when a fare-based incentive is proposed.
- **Not a user:** commuters. Nothing in this proposal is commuter-facing.

## 3. Evidence from public data (June to November 2026, 185 stations)

For each station, morning direction = (tap-outs minus tap-ins) / (all taps) on weekdays, 7.00am to 9.59am, averaged over its six monthly values (August to November for the three Circle Line stations that opened in July). A negative value means most people are leaving: a residential station. 169 of 185 stations reverse direction in the evening peak, which supports reading the measure as commuting.

**The method agrees with LTA's choice.** 11 of the 20 most residential stations are in the scheme area. The scheme area is 18% of stations (33 of 185) but holds 33% of residential stations (24 of 72, using a cut-off of -0.3).

| Area | Stations | Residential stations | Weekday morning tap-ins at residential stations (per day) |
| --- | --- | --- | --- |
| Scheme area (NEL Kovan to Punggol Coast, SPLRT) | 33 | 24 | about 90,000 |
| Bukit Panjang LRT | 13 | 9 | about 25,000 |
| All other stations | 139 | 39 | about 296,000 |

Tap-ins per day are each month's weekday 7.00–9.59am tap-ins divided by that month's weekdays in `dim_date`, averaged over the six months.

**Month by month, the ranking depends on the metric.** Ranking corridors (the scheme area, Bukit Panjang LRT, and each other line) by share of residential stations, the scheme area is first on the six-month average (73% against Bukit Panjang LRT's 69%) and in four of six months. Bukit Panjang LRT edges it in July (69% vs 64%) and August (62% vs 61%). Ranked by residential tap-in volume, the North-South Line leads in every month. One month alone would give a different answer, which is why the screen needs a stated metric and more than one month.

**Two kinds of candidate appear:**
- **High share, small corridor:** Bukit Panjang LRT. 9 of 13 stations are residential (Keat Hong, South View and Segar are among the 5 most residential stations in the network). It feeds the Downtown Line at Bukit Panjang and the North-South Line at Choa Chu Kang.
- **High volume, large lines:** the residential stations on the North-South and East-West Lines carry far more morning tap-ins in total, but they are spread along long lines.

Station taps cannot show which of these is more crowded on board. That needs line-load data, which LTA holds and this dataset lacks.

## 4. Goals and non-goals

**Goals**
1. Rank corridors every month with one documented, repeatable method.
2. Show clearly which signals public data cannot provide, so the screen is never read as a decision.

**Non-goals**
- Setting fares or designing the incentive.
- Targeting individual commuters or using personal travel data.
- A commuter-facing app or real-time crowd information.

## 5. Existing solutions

| Existing measure | What it does | Gap this proposal looks at |
| --- | --- | --- |
| Free morning off-peak rail rides (NEL and SPLRT) | Free first rail trip outside the morning peak in one corridor | Which corridor, if any, could come next |
| Enhanced Travel Smart Journeys | Bus rebates around the free rail window, or for switching to express buses | Same corridor as above |
| Morning pre-peak fares (islandwide) | Up to 50 cents off for tapping in before 7.45am | Not targeted by corridor |
| LTA internal fare-card and train-load data | Full trip and load data | Not public; this proposal is a transparent public-data benchmark against it |

## 6. Proposed solution

A monthly corridor view, refreshed by the existing pipeline (monthly LTA DataMall pull, PostgreSQL, Python charts).

- **As a** planning officer, **I want** each corridor's residential share and morning tap-in volume in one table **so that** I can shortlist corridors quickly.
- **As a** planning officer, **I want** to see whether a corridor stays residential across months **so that** I do not act on one unusual month.
- **As a** reviewer, **I want** every metric's method and limits stated **so that** I know what it cannot tell me.

## 7. Alternatives considered

- **Rejected: a station-typology map with fixed labels.** Labels flip on cut-off noise: 21 of the 25 direction-group changes are stations within 0.1 of a cut-off, so planners would learn to ignore it.
- **Rejected: an interchange capacity view.** Interchanges carry about 2× the morning tap-ins of single-line stations in every month, but planners already know this; it informs no new decision.

## 8. Success metrics

| Metric | Baseline | Target |
| --- | --- | --- |
| **Primary:** back-test against the known choice (public data only) | Scheme area first on residential share in 4 of 6 months and on the six-month average (June to November 2026) | First on the multi-month average, and in the top 2 every month |
| Secondary: agreement with LTA's own corridor ranking (top 3) | Unknown; needs LTA input | Same top 3, or a clear reason for each difference |
| Time to produce a corridor comparison | Ad hoc analysis | Refreshed automatically each month |
| **Guardrail:** month-to-month stability of each station's group | 86% of stations keep their direction group all six months; changes cluster within 0.1 of ±0.3, and none goes directly between residential and job centre | No corridor flagged on one month alone |
| **Guardrail:** no corridor recommended on direction alone | Not applicable | Every shortlist checked against line-load data |

## 9. Requirements

**Must have**
- Monthly refresh using holiday-aware day counts (already built).
- Station codes mapped consistently across the July 2026 renumbering (already built: `station_code_alias` and the `station_volume` view).
- A written method note: definitions, cut-offs, known limits, and the ranking metric.
- Flag sustained shifts inside a corridor (two months outside a station's prior range) instead of silently re-ranking on them.

**Nice to have**
- Map view by corridor.
- Grouping by clustering instead of fixed cut-offs.

## 10. Risks and limits

- **Taps are not train load.** Crowding on a line comes from everyone boarding upstream, which station-level data cannot show.
- **Shifts inside a corridor.** Between September and October, morning tap-ins at Tongkang, Layar and Renjong (Sengkang West LRT, inside the scheme area) rose from 5,253 to 19,570, 11,235 to 27,365 and 3,166 to 10,742, and stayed there in November. A screen that only re-ranks would absorb this without anyone noticing; it must be flagged.
- **Hourly data.** Hours cannot be split at 7.30am, the scheme's cut-off.
- **No before-and-after.** The archive starts in June 2026, after the scheme launched, so this data cannot measure its effect. LTA's reported 8% is the reference.
- **Duplicate work.** LTA may already screen corridors with better data.

## 11. Rollout and decision

1. **Validate:** one conversation with an LTA planning officer. Does this match how corridors are screened, and which ranking metric would they use?
2. **Back-test:** done on June to November 2026 (section 8); repeat as months are added.
3. **Pilot:** share three months of the corridor view with the team for one review cycle.

**Stop if:** LTA's internal ranking differs on the top 3 corridors for reasons public data cannot capture, or an internal tool already covers this.

## Sources

- [LTA: 8% of NEL commuters shift out of morning peak (4 Mar 2026)](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/3/news-releases/8-percent-nel-commuters-shift-out-morning-peak-travel.html)
- [LTA: Free Morning Off-Peak Rail Rides (Oct 2025)](https://www.lta.gov.sg/content/ltagov/en/newsroom/2025/10/news-releases/free_morning_off-peak_rail_rides.html)
- [PTC: Morning pre-peak fares](https://www.ptc.gov.sg/fares/morning-pre-peak-fares/)
- Station figures: `sql/views.sql` (`station_volume`, `station_month_profile`) and `sql/queries/11_six_month_profile.sql`, June to November 2026; stability and Sengkang West figures from [finding.md](finding.md).
