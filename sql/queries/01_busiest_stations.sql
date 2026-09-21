SELECT
    station_code,
    SUM(tap_in_volume + tap_out_volume) AS total_volume
FROM
    fact_station_volume
GROUP BY
    station_code
ORDER BY
    total_volume DESC;