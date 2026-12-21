-- Analysis views. Safe to re-run: src/analyze.py applies this file before it
-- runs the queries in sql/queries/, so they always see the current logic.

-- ============================================================
-- station_volume: ridership under current station codes
-- ============================================================

-- Rows LTA filed under a retired code (see station_code_alias in schema.sql)
-- are added to the current code. In July 2026 Bayfront and Marina Bay appear
-- under both their old and new codes, each covering part of the month; this
-- sums them back into one row per station, day type and hour.
-- Every query in sql/queries/ reads from this view, not fact_station_volume.
CREATE OR REPLACE VIEW station_volume AS
SELECT
    f.year_month,
    COALESCE(a.current_code, f.station_code) AS station_code,
    f.day_type,
    f.hour,
    SUM(f.tap_in_volume)  AS tap_in_volume,
    SUM(f.tap_out_volume) AS tap_out_volume
FROM fact_station_volume f
LEFT JOIN station_code_alias a ON f.station_code = a.old_code
GROUP BY 1, 2, 3, 4;


-- ============================================================
-- station_month_profile: one row per station per month
-- ============================================================

-- The two headline measures side by side, with the groups used in the
-- write-up, so 08-10 can compare months without repeating the maths.
--   am_flow / pm_flow:  weekday net flow, hours 7-9 and 17-19 (as in 06)
--   peak_to_lull_ratio: busiest / quietest weekday hour, 7-20 (as in 07)
--   weekend_to_weekday_ratio: per-day weekend / per-day weekday (as in 07)
--   direction_group:  morning net flow cut at +-0.3
--   typology_group:   weekend share cut at 0.5 and 1.0; stations with a
--                     peak-to-lull ratio above 10 that aren't weekend-quiet or
--                     weekend-heavy are 'sharp_peak' (the Tuas stretch)
CREATE OR REPLACE VIEW station_month_profile AS
WITH flows AS (
    SELECT
        year_month,
        station_code,
        (SUM(tap_out_volume) FILTER (WHERE hour BETWEEN 7 AND 9)
            - SUM(tap_in_volume) FILTER (WHERE hour BETWEEN 7 AND 9))::numeric
            / SUM(tap_out_volume + tap_in_volume) FILTER (WHERE hour BETWEEN 7 AND 9) AS am_flow,
        (SUM(tap_out_volume) FILTER (WHERE hour BETWEEN 17 AND 19)
            - SUM(tap_in_volume) FILTER (WHERE hour BETWEEN 17 AND 19))::numeric
            / SUM(tap_out_volume + tap_in_volume) FILTER (WHERE hour BETWEEN 17 AND 19) AS pm_flow
    FROM station_volume
    WHERE day_type = 'WEEKDAY'
    GROUP BY year_month, station_code
),

hourly_weekday_volume AS (
    SELECT year_month, station_code, hour, SUM(tap_in_volume + tap_out_volume) AS total_hourly_volume
    FROM station_volume
    WHERE day_type = 'WEEKDAY'
      AND hour BETWEEN 7 AND 20
    GROUP BY year_month, station_code, hour
),

peak_shape AS (
    SELECT
        year_month,
        station_code,
        MAX(total_hourly_volume)::numeric / MIN(total_hourly_volume) AS peak_to_lull_ratio
    FROM hourly_weekday_volume
    GROUP BY year_month, station_code
),

day_counts AS (
    SELECT
        date_trunc('month', date)::date AS year_month,
        CASE WHEN is_weekend OR is_public_holiday THEN 'WEEKENDS/HOLIDAY' ELSE 'WEEKDAY' END AS day_type,
        COUNT(*) AS n_days
    FROM dim_date
    GROUP BY 1, 2
),

day_type_volume AS (
    SELECT
        v.year_month,
        v.station_code,
        SUM(v.tap_in_volume + v.tap_out_volume) FILTER (WHERE v.day_type = 'WEEKDAY')::numeric
            / MAX(c.n_days) FILTER (WHERE v.day_type = 'WEEKDAY') AS weekday_per_day,
        SUM(v.tap_in_volume + v.tap_out_volume) FILTER (WHERE v.day_type = 'WEEKENDS/HOLIDAY')::numeric
            / MAX(c.n_days) FILTER (WHERE v.day_type = 'WEEKENDS/HOLIDAY') AS weekend_per_day
    FROM station_volume v
    JOIN day_counts c ON v.year_month = c.year_month AND v.day_type = c.day_type
    GROUP BY v.year_month, v.station_code
),

line_type AS (
    SELECT station_code, BOOL_AND(line LIKE '%LRT') AS is_lrt
    FROM station_line
    GROUP BY station_code
),

measures AS (
    SELECT
        f.year_month,
        f.station_code,
        f.am_flow,
        f.pm_flow,
        p.peak_to_lull_ratio,
        d.weekend_per_day / d.weekday_per_day AS weekend_to_weekday_ratio
    FROM flows f
    JOIN peak_shape p USING (year_month, station_code)
    JOIN day_type_volume d USING (year_month, station_code)
)

SELECT
    m.year_month,
    m.station_code,
    s.station_name,
    l.is_lrt,
    m.am_flow,
    m.pm_flow,
    m.peak_to_lull_ratio,
    m.weekend_to_weekday_ratio,
    CASE
        WHEN m.am_flow < -0.3 THEN 'residential'
        WHEN m.am_flow >  0.3 THEN 'job_centre'
        ELSE 'mixed'
    END AS direction_group,
    CASE
        WHEN m.weekend_to_weekday_ratio < 0.5 THEN 'weekday_only'
        WHEN m.weekend_to_weekday_ratio > 1.0 THEN 'weekend_heavy'
        WHEN m.peak_to_lull_ratio > 10        THEN 'sharp_peak'
        ELSE 'everyday'
    END AS typology_group
FROM measures m
JOIN dim_station s ON m.station_code = s.station_code
JOIN line_type   l ON m.station_code = l.station_code;
