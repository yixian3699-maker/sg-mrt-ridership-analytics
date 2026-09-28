-- Average weekday tap-in volume by hour, split by interchange vs single-line
-- stations. Supports the headline finding from 04_interchange_vs_single.sql:
-- this shows *where in the day* the interchange/single-line gap comes from
-- (the AM commute peak), not just the overall average.
SELECT
    year_month,
    CASE
        WHEN dim_station.is_interchange THEN 'interchange'
        ELSE 'single_line'
    END AS station_type,
    hour,
    AVG(tap_in_volume) AS avg_tap_in_volume
FROM
    fact_station_volume
JOIN dim_station ON fact_station_volume.station_code = dim_station.station_code
WHERE
    day_type = 'WEEKDAY'
    AND hour IS NOT NULL
GROUP BY
    year_month, 
    station_type,
    hour
ORDER BY
    station_type,
    hour;
