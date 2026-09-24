-- Early exploration. Rows are monthly totals, so this compares ~20 weekdays
-- against ~11 weekend days and overstates weekdays ~2x. For a per-day
-- comparison see 07_station_typology.sql.
SELECT
    day_type,
    AVG(tap_in_volume + tap_out_volume) AS avg_volume
FROM
    fact_station_volume
GROUP BY
    day_type
ORDER BY
    day_type;