SELECT
    day_type,
    hour,
    SUM(tap_in_volume + tap_out_volume) AS total_volume
FROM
    fact_station_volume
GROUP BY
    day_type,
    hour
ORDER BY
    day_type,
    hour;
