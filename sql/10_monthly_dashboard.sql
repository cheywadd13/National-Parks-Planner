-- Aggregate each fact independently before joining: prevents fan-out and
-- preserves weather-only months. Parameters are bound by psycopg.
WITH w AS (
 SELECT month, avg(avg_temp_c) AS avg_temp_c,
        avg(total_precip_mm) AS total_precip_mm,
        avg(total_snowfall_cm) AS total_snowfall_cm,
        count(avg_temp_c) AS temperature_years,
        count(total_precip_mm) AS precipitation_years,
        count(total_snowfall_cm) AS snowfall_years
 FROM public.weather
 WHERE park_code = %(park_code)s AND year BETWEEN %(start_year)s AND %(end_year)s
 GROUP BY month
), v AS (
 SELECT month, avg(recreation_visits) AS recreation_visits,
        count(recreation_visits) AS visitation_years
 FROM public.visitation
 WHERE park_code = %(park_code)s AND year BETWEEN %(start_year)s AND %(end_year)s
 GROUP BY month
)
SELECT p.park_code, p.park_name, m.month, w.avg_temp_c,
       w.total_precip_mm, w.total_snowfall_cm, v.recreation_visits,
       coalesce(w.temperature_years,0) AS temperature_years,
       coalesce(w.precipitation_years,0) AS precipitation_years,
       coalesce(w.snowfall_years,0) AS snowfall_years,
       coalesce(v.visitation_years,0) AS visitation_years,
       100.0 * v.recreation_visits /
         nullif(max(v.recreation_visits) OVER (),0) AS pct_of_peak_visitation
FROM public.parks p CROSS JOIN generate_series(1,12) AS m(month)
LEFT JOIN w ON w.month=m.month LEFT JOIN v ON v.month=m.month
WHERE p.park_code=%(park_code)s
ORDER BY m.month;
