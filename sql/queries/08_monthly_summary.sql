-- One row per month: do the headline numbers hold from month to month?
-- Reads station_month_profile (sql/views.sql), which already maps the July
-- 2026 station renumbering onto current codes.
--   reversing_share: stations whose morning and evening net flow have
--                    opposite signs (the commuting check from 06)
--   am_pm_corr:      correlation of morning vs evening net flow
--   am_weekend_corr: correlation of morning net flow vs weekend share
--                    (near 0 = the two measures say different things)

SELECT
    year_month,
    COUNT(*)                                                    AS stations,
    ROUND(AVG((SIGN(am_flow) <> SIGN(pm_flow))::int), 3)        AS reversing_share,
    ROUND(CORR(am_flow, pm_flow)::numeric, 3)                   AS am_pm_corr,
    ROUND(CORR(am_flow, weekend_to_weekday_ratio)::numeric, 3)  AS am_weekend_corr,
    COUNT(*) FILTER (WHERE direction_group = 'residential')     AS residential,
    COUNT(*) FILTER (WHERE direction_group = 'mixed')           AS mixed,
    COUNT(*) FILTER (WHERE direction_group = 'job_centre')      AS job_centre,
    COUNT(*) FILTER (WHERE typology_group = 'weekday_only')     AS weekday_only,
    COUNT(*) FILTER (WHERE typology_group = 'everyday')         AS everyday,
    COUNT(*) FILTER (WHERE typology_group = 'sharp_peak')       AS sharp_peak,
    COUNT(*) FILTER (WHERE typology_group = 'weekend_heavy')    AS weekend_heavy,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY am_flow)::numeric, 3)                  AS median_am_flow,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY peak_to_lull_ratio)::numeric, 2)       AS median_peak_to_lull,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY weekend_to_weekday_ratio)::numeric, 2) AS median_weekend_share
FROM station_month_profile
GROUP BY year_month
ORDER BY year_month;
