SELECT
    year_month,
    CASE
        WHEN dim_station.is_interchange THEN 'interchange'
        ELSE 'single_line'
    END AS station_type,
    AVG(tap_in_volume + tap_out_volume) AS avg_total_volume,
    AVG(tap_in_volume) FILTER (
        WHERE day_type = 'WEEKDAY' AND hour BETWEEN 7 AND 9
    ) AS avg_weekday_morning_tap_in
FROM
    fact_station_volume
JOIN dim_station ON fact_station_volume.station_code = dim_station.station_code
GROUP BY
    year_month, station_type
ORDER BY
    station_type;