-- The stations that changed direction group in 09, month by month, with the
-- weekday morning (7-9) tap counts behind the net flow. Shows whether a change
-- came from more people leaving, fewer arriving, or a step change in volume.

WITH changed AS (
    SELECT station_code
    FROM station_month_profile
    GROUP BY station_code
    HAVING COUNT(DISTINCT direction_group) > 1
),

am_taps AS (
    SELECT
        year_month,
        station_code,
        SUM(tap_in_volume)  FILTER (WHERE hour BETWEEN 7 AND 9) AS am_tap_in,
        SUM(tap_out_volume) FILTER (WHERE hour BETWEEN 7 AND 9) AS am_tap_out
    FROM station_volume
    WHERE day_type = 'WEEKDAY'
    GROUP BY year_month, station_code
)

SELECT
    p.station_name,
    p.station_code,
    p.is_lrt,
    p.year_month,
    a.am_tap_in,
    a.am_tap_out,
    ROUND(p.am_flow, 3)                   AS am_flow,
    p.direction_group,
    ROUND(p.weekend_to_weekday_ratio, 2)  AS weekend_share,
    p.typology_group
FROM station_month_profile p
JOIN changed c USING (station_code)
JOIN am_taps a USING (year_month, station_code)
ORDER BY p.station_name, p.year_month;
