WITH hourly_weekday_volume AS (
    SELECT
        station_code,
        hour,
        SUM(tap_in_volume + tap_out_volume) AS total_hourly_volume
    FROM fact_station_volume
    WHERE day_type = 'WEEKDAY'
      AND hour BETWEEN 7 AND 20
    GROUP BY station_code, hour
),

peak_shape AS (
    SELECT
        station_code,
        MAX(total_hourly_volume) AS max_vol,
        MIN(total_hourly_volume) AS min_vol,
        MAX(total_hourly_volume) / MIN(total_hourly_volume) AS peak_to_lull_ratio
    FROM hourly_weekday_volume
    GROUP BY station_code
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
-- divided by day counts before comparing. August 2026: 20 weekdays, 11 weekend/
-- holiday days (10 weekend days + National Day observed Mon 10 Aug). Hardcoded
-- because dim_date isn't populated yet; must change when other months are loaded.
day_type_volume AS (
    SELECT
        station_code,
        SUM(tap_in_volume + tap_out_volume) FILTER (WHERE day_type = 'WEEKDAY') / 20.0 AS weekday_per_day,
        SUM(tap_in_volume + tap_out_volume) FILTER (WHERE day_type = 'WEEKENDS/HOLIDAY') / 11.0 AS weekend_per_day
    FROM fact_station_volume
    GROUP BY station_code
)

SELECT
    s.station_code,
    s.station_name,
    l.is_lrt,
    p.peak_to_lull_ratio,
    p.max_vol,
    p.min_vol,
    d.weekend_per_day / d.weekday_per_day AS weekend_to_weekday_ratio
FROM peak_shape p
JOIN day_type_volume d ON p.station_code = d.station_code
JOIN dim_station s ON p.station_code = s.station_code
JOIN line_type l ON p.station_code = l.station_code
ORDER BY p.peak_to_lull_ratio DESC;
