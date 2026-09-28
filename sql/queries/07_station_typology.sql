-- One row per station per year_month.

WITH hourly_weekday_volume AS (
    SELECT
        year_month,
        station_code,
        hour,
        SUM(tap_in_volume + tap_out_volume) AS total_hourly_volume
    FROM fact_station_volume
    WHERE day_type = 'WEEKDAY'
      AND hour BETWEEN 7 AND 20
    GROUP BY year_month, station_code, hour
),

peak_shape AS (
    SELECT
        year_month,
        station_code,
        MAX(total_hourly_volume) AS max_vol,
        MIN(total_hourly_volume) AS min_vol,
        MAX(total_hourly_volume) / MIN(total_hourly_volume) AS peak_to_lull_ratio
    FROM hourly_weekday_volume
    GROUP BY year_month, station_code
),

-- LRT only if every line the station serves is LRT, so Bukit Panjang (BP6/DT1)
-- counts as MRT.
line_type AS (
    SELECT
        station_code,
        BOOL_AND(line LIKE '%LRT') AS is_lrt
    FROM station_line
    GROUP BY station_code
),

-- LTA's monthly file sums each day_type over the whole month, so totals must be
-- divided by day counts before comparing. dim_date supplies the count per month,
-- labelled the way LTA does: weekends and public holidays (incl. observed days)
-- are 'WEEKENDS/HOLIDAY'.
day_counts AS (
    SELECT
        date_trunc('month', date)::date AS year_month,
        CASE WHEN is_weekend OR is_public_holiday THEN 'WEEKENDS/HOLIDAY' ELSE 'WEEKDAY' END AS day_type,
        COUNT(*) AS n_days
    FROM dim_date
    GROUP BY 1, 2
),

per_day_volume AS (
    SELECT
        f.year_month,
        f.station_code,
        f.day_type,
        SUM(f.tap_in_volume + f.tap_out_volume) / c.n_days AS volume_per_day
    FROM fact_station_volume f
    JOIN day_counts c ON f.year_month = c.year_month AND f.day_type = c.day_type
    GROUP BY f.year_month, f.station_code, f.day_type, c.n_days
),

day_type_volume AS (
    SELECT
        year_month,
        station_code,
        MAX(volume_per_day) FILTER (WHERE day_type = 'WEEKDAY') AS weekday_per_day,
        MAX(volume_per_day) FILTER (WHERE day_type = 'WEEKENDS/HOLIDAY') AS weekend_per_day
    FROM per_day_volume
    GROUP BY year_month, station_code
)

SELECT
    p.year_month,
    s.station_code,
    s.station_name,
    l.is_lrt,
    p.peak_to_lull_ratio,
    p.max_vol,
    p.min_vol,
    d.weekend_per_day / d.weekday_per_day AS weekend_to_weekday_ratio
FROM peak_shape p
JOIN day_type_volume d ON p.station_code = d.station_code AND p.year_month = d.year_month
JOIN dim_station s ON p.station_code = s.station_code
JOIN line_type l ON p.station_code = l.station_code
ORDER BY p.year_month, p.peak_to_lull_ratio DESC;
