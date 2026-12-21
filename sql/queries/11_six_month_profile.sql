-- One row per station: the average of its monthly values over every loaded
-- month (June-November 2026 at the time of writing). This is what the
-- direction and typology charts plot, so a single unusual month can't put a
-- station somewhere it doesn't usually sit.
-- A station's first month in the data is skipped if it isn't the first
-- loaded month: Keppel, Cantonment and Prince Edward Road opened on
-- 12 Jul 2026, so July is a part-month for them and their average covers
-- August onwards.

WITH first_seen AS (
    SELECT station_code, MIN(year_month) AS first_month
    FROM station_month_profile
    GROUP BY station_code
),

full_months AS (
    SELECT p.*
    FROM station_month_profile p
    JOIN first_seen f USING (station_code)
    WHERE p.year_month > f.first_month
       OR f.first_month = (SELECT MIN(year_month) FROM station_month_profile)
)

SELECT
    station_code,
    station_name,
    is_lrt,
    COUNT(*)                          AS months,
    MIN(year_month)                   AS first_month,
    MAX(year_month)                   AS last_month,
    AVG(am_flow)                      AS am_flow,
    AVG(pm_flow)                      AS pm_flow,
    AVG(am_flow) + AVG(pm_flow)       AS am_pm_imbalance,
    AVG(peak_to_lull_ratio)           AS peak_to_lull_ratio,
    AVG(weekend_to_weekday_ratio)     AS weekend_to_weekday_ratio,
    CASE
        WHEN AVG(am_flow) < -0.3 THEN 'residential'
        WHEN AVG(am_flow) >  0.3 THEN 'job_centre'
        ELSE 'mixed'
    END AS direction_group
FROM full_months
GROUP BY station_code, station_name, is_lrt
ORDER BY am_flow DESC;
