-- Net directional flow per station per month, weekday AM (7-9) and PM (17-19) peaks:
-- (tap_out - tap_in) / (tap_out + tap_in). Positive = people arriving (job-centre),
-- negative = people leaving (residential).
-- am_pm_imbalance: a commuter station flips sign between peaks, so this is near 0;
--   far from 0 means both peaks share a direction (not a simple commute node).
-- commute_strength: how strongly it flips. Near 0 on both columns = balanced station.
-- One row per station per year_month; ratios within a month, so day counts cancel out.

WITH flows AS (
    SELECT
        year_month,
        station_code,
        (SUM(tap_out_volume) FILTER (WHERE hour BETWEEN 7 AND 9)
            - SUM(tap_in_volume) FILTER (WHERE hour BETWEEN 7 AND 9))
            / SUM(tap_out_volume + tap_in_volume) FILTER (WHERE hour BETWEEN 7 AND 9) AS am_flow,
        (SUM(tap_out_volume) FILTER (WHERE hour BETWEEN 17 AND 19)
            - SUM(tap_in_volume) FILTER (WHERE hour BETWEEN 17 AND 19))
            / SUM(tap_out_volume + tap_in_volume) FILTER (WHERE hour BETWEEN 17 AND 19) AS pm_flow
    FROM fact_station_volume
    WHERE day_type = 'WEEKDAY'
    GROUP BY year_month, station_code
)

SELECT
    f.year_month,
    s.station_code,
    s.station_name,
    f.am_flow,
    f.pm_flow,
    f.am_flow + f.pm_flow AS am_pm_imbalance,
    f.am_flow - f.pm_flow AS commute_strength

FROM flows f
JOIN dim_station s ON f.station_code = s.station_code
ORDER BY f.year_month, ABS(f.am_flow + f.pm_flow) DESC;
