> **Draft note:** this PRD's feature idea, target-user framing, and prioritisation call
> were drafted by Claude at the user's request as a starting point, not a finished
> answer. The point of the PM angle (per PLANNING.md Section 5) is to demonstrate your
> own product judgment in an interview — read this critically, change what you'd argue
> differently, and be ready to defend or extend it live without notes.

# One-page PRD: Peak-Avoidance Nudge for Interchange Commuters

**Problem statement**

Interchange stations carry a disproportionate share of weekday peak-hour ridership:
2.07x the AM (7-9am) tap-in volume of single-line stations, and 3.3x across the full
day (`reports/finding.md`, August 2026 data, 185 stations). This concentration makes
interchange stations the most likely near-term pinch point for platform crowding and
transfer congestion as ridership grows, and the natural first target for any
crowding-mitigation effort, since they carry the load disproportionately relative to
their numbers (a minority of the network's 185 stations).

**Target user**

Weekday commuters who regularly tap in at top interchange stations during the 7-9am
peak window — a population identifiable from existing farecard/app data without new
instrumentation.

**Proposed feature**

An in-app push notification, sent 30-45 minutes before a commuter's usual weekday
travel time (inferred from their tap-in history), showing live crowding level at
their usual interchange station and offering a small fare-rebate incentive (similar
in spirit to LTA's existing Travel Smart Rewards) to shift their departure 20-30
minutes earlier or later. No new infrastructure required — it reallocates existing
demand across the hour rather than trying to add capacity.

**Success metric**

Primary: % reduction in 7-9am tap-in volume at the top 5 interchange stations
(by total volume) among opted-in users, measured over a pilot period.
Secondary: notification opt-in rate and incentive redemption rate, as a leading
indicator of whether the mechanism is engaging enough to matter before judging the
primary metric.

**Prioritisation (RICE)**

- **Reach:** high — every weekday commuter passing through a top interchange station
  during peak, a meaningful share of total network volume per the finding.
- **Impact:** medium — a nudge shifts behaviour at the margin; it will not eliminate
  the gap, but even a modest redistribution measurably flattens the peak.
- **Confidence:** medium-low — the underlying finding is one month of data with no
  behavioural experiment yet showing commuters will actually respond to a nudge.
- **Effort:** medium — needs a real-time (or near-real-time) crowding signal, push
  notification integration, and an incentive budget; no new track or platform
  infrastructure.

**Call:** promising enough to pilot, not yet enough to commit to full rollout. Given
the confidence gap, the right next step is a small A/B pilot at 1-2 interchange
stations, run alongside re-confirming the underlying finding once a few more months
of ridership data have loaded, rather than building this for the whole network
up front.
