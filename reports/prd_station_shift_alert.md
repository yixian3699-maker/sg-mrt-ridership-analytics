# PRD: Monthly station-shift alert

**Status:** proposal built on public LTA DataMall data (June–November 2026). Figures
come from [finding.md](finding.md); anything about how LTA or the operators work
today is an open question, not a fact.

## Problem

Planners treat a station's character (residential, job centre, weekend
destination) as fixed between reviews. Most of the time it is: morning net flow
correlates 0.986–0.998 between consecutive months, and 157 of 182 stations keep
the same direction group for all six months. So when a station does change,
nobody is looking for it, and the changes that matter get lost among the ones
that don't:

- **A real shift:** between September and October, morning tap-ins went from
  5,253 to 19,570 at Tongkang, 11,235 to 27,365 at Layar and 3,166 to 10,742 at
  Renjong (Sengkang West LRT), and stayed at the new level in November.
- **A seasonal swing:** Dover's morning tap-outs fall from 164,903 in July to
  52,976 in September; it drops out of the job-centre group in June and
  September, the two months with school holidays.
- **Noise:** 21 of the 25 direction-group changes are stations whose average
  sits within 0.1 of a ±0.3 cut-off. A label-based report flags these too.

**Problem statement:** network planners have no routine way to tell, each month,
which stations have *really* changed how they are used, as opposed to wobbling
across a cut-off or following the school calendar.

## Target user

Network and feeder-service planners (LTA, SMRT, SBS Transit) who set bus feeder
and LRT service levels. Not commuters; nothing here is public-facing.

## Proposed feature

A monthly **station-shift alert**, run by the existing pipeline after each LTA
refresh. For each station it compares the new month with that station's own
history and puts every change into one of three bins:

1. **Sustained shift** (alert): weekday morning tap-ins or net flow move outside
   the station's prior range and stay there a second month. Sengkang West would
   have been flagged with November's data.
2. **Seasonal** (note): the move matches the same calendar period seen before
   (school holidays). Needs a year of history to recognise.
3. **Cut-off wobble** (suppressed): the group label changed but the value moved
   less than its normal month-to-month range.

Output: a short ranked list with the tap counts behind each alert, not a dashboard.

## Why this, and why now

- **Why now:** the archive has just reached six months, enough to define each
  station's normal range. LTA only serves recent months, so the pipeline is
  already pulling every month; the alert reuses it.
- **Rejected: a station-typology map with fixed labels.** Labels flip on noise
  (21 of 25 changes), so planners would learn to ignore it.
- **Rejected: an interchange capacity view.** Interchanges carrying about 2× the
  tap-ins of single-line stations is true in every month, but planners already
  know it; it informs no new decision.

## Success metrics

- **Primary: alert precision.** Share of alerts a planner marks "worth a
  review", logged with each monthly list. Target set after the pilot.
- **Guardrail 1: alert volume.** Alerts per month stay small enough to read in
  one sitting. Back-test: across June–November, the rule should flag the three
  Sengkang West stations and not the 21 near-cut-off changes.
- **Guardrail 2: missed shifts.** Count of changes planners learn about from
  elsewhere (e.g. a new estate opening) that the alert did not flag, collected
  in the pilot review.

## Risks and open questions

- **No origin-destination data.** Taps show where trips start and end per
  station, not between which stations, so the alert can say *that* Tongkang
  changed, not where the new riders go.
- **Monthly totals only.** LTA publishes monthly totals per hour and day type,
  so a shift is visible a month late and can't be dated within the month.
- **Causes are unverified.** New flats or a bus change fit Sengkang West; school
  terms fit Dover. The alert reports *what* moved; a planner has to find out why.
- **Small stations are noisy.** LRT stops are 38 of 182 stations but 11 of the
  25 direction changes, so they need a minimum-volume rule.
- **Open:** do planners already get this from fare-card data? If so, this is a
  public-data benchmark, not a new tool.

## Rollout

1. **MVP (back-test):** run the rule on June–November 2026; check it flags
   Sengkang West and suppresses the cut-off cases.
2. **Pilot:** send three monthly lists to one planning team and log precision.
3. **Seasonal bin:** switch on once the archive covers a full year, and check
   school-linked stations against MOE term dates.

**Stop if** planners already see these shifts in internal data, or precision
stays too low to be worth reading.
