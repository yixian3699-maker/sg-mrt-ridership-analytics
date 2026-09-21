SELECT
    day_type,
    AVG(tap_in_volume + tap_out_volume) AS avg_volume
FROM
    fact_station_volume
GROUP BY
    day_type
ORDER BY
    day_type;