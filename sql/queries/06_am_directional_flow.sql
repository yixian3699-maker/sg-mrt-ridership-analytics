SELECT s.station_name, (SUM(TAP_OUT_VOLUME) - SUM(TAP_IN_VOLUME))/(SUM(TAP_IN_VOLUME) + SUM(TAP_OUT_VOLUME)) AS DIRECTIONAL_FLOW 
FROM fact_station_volume f 
JOIN dim_station s ON f.station_code = s.station_code
WHERE hour BETWEEN 7 AND 9
AND day_type = 'WEEKDAY'
GROUP BY s.STATION_code
ORDER BY DIRECTIONAL_FLOW DESC
