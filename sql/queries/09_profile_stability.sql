-- Per station: does it stay in the same direction group (morning net flow cut
-- at +-0.3) and typology group (weekend share / peakiness) every month?
-- Only stations with data in every loaded month are compared, so the three
-- Circle Line Stage 6 stations that opened mid-July 2026 are left out.
-- Renumbered stations (Bayfront, Marina Bay) are already merged by the view.

WITH months AS (
    SELECT COUNT(DISTINCT year_month) AS n_months FROM station_month_profile
),

per_station AS (
    SELECT
        station_code,
        station_name,
        is_lrt,
        COUNT(*)                                    AS months_present,
        MIN(year_month)                             AS first_month,
        MAX(year_month)                             AS last_month,
        COUNT(DISTINCT direction_group)             AS n_direction_groups,
        COUNT(DISTINCT typology_group)              AS n_typology_groups,
        STRING_AGG(direction_group, ' > ' ORDER BY year_month) AS direction_by_month,
        STRING_AGG(typology_group,  ' > ' ORDER BY year_month) AS typology_by_month,
        ROUND(AVG(am_flow), 3)                      AS am_flow_mean,
        ROUND(MIN(am_flow), 3)                      AS am_flow_min,
        ROUND(MAX(am_flow), 3)                      AS am_flow_max,
        ROUND(AVG(weekend_to_weekday_ratio), 2)     AS weekend_share_mean,
        ROUND(MIN(weekend_to_weekday_ratio), 2)     AS weekend_share_min,
        ROUND(MAX(weekend_to_weekday_ratio), 2)     AS weekend_share_max
    FROM station_month_profile
    GROUP BY station_code, station_name, is_lrt
)

SELECT
    p.*,
    p.n_direction_groups = 1 AS direction_stable,
    p.n_typology_groups = 1  AS typology_stable
FROM per_station p
CROSS JOIN months m
WHERE p.months_present = m.n_months
ORDER BY (p.n_direction_groups + p.n_typology_groups) DESC, p.station_name;
