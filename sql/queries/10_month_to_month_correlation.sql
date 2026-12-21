-- For each pair of consecutive months: how closely does each station's value
-- in one month predict the next? Correlation across stations present in both
-- months, plus the share of stations that kept their group.

WITH pairs AS (
    SELECT
        a.year_month AS from_month,
        b.year_month AS to_month,
        a.am_flow AS am_a, b.am_flow AS am_b,
        a.pm_flow AS pm_a, b.pm_flow AS pm_b,
        a.weekend_to_weekday_ratio AS wk_a, b.weekend_to_weekday_ratio AS wk_b,
        LN(a.peak_to_lull_ratio) AS ptl_a, LN(b.peak_to_lull_ratio) AS ptl_b,
        a.direction_group = b.direction_group AS same_direction,
        a.typology_group  = b.typology_group  AS same_typology
    FROM station_month_profile a
    JOIN station_month_profile b
      ON a.station_code = b.station_code
     AND b.year_month = (a.year_month + INTERVAL '1 month')::date
)

SELECT
    from_month,
    to_month,
    COUNT(*)                                         AS stations,
    ROUND(CORR(am_a, am_b)::numeric, 3)              AS am_flow_corr,
    ROUND(CORR(pm_a, pm_b)::numeric, 3)              AS pm_flow_corr,
    ROUND(CORR(wk_a, wk_b)::numeric, 3)              AS weekend_share_corr,
    ROUND(CORR(ptl_a, ptl_b)::numeric, 3)            AS log_peak_to_lull_corr,
    ROUND(AVG(same_direction::int), 3)               AS same_direction_share,
    ROUND(AVG(same_typology::int), 3)                AS same_typology_share
FROM pairs
GROUP BY from_month, to_month
ORDER BY from_month;
