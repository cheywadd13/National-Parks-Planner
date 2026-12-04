-- Approved and applied December 4, 2026 after successful normalization.
-- Historical migration: do not rerun on the already constrained live schema.
-- No measurement is replaced or deleted. Existing nullable measures stay nullable.
BEGIN;
SET LOCAL lock_timeout='5s';
SET LOCAL statement_timeout='30s';
ALTER TABLE public.parks_entity
 ADD CONSTRAINT park_name_nonempty CHECK (park_name IS NOT NULL AND btrim(park_name)<>''),
 ADD CONSTRAINT park_latitude_valid CHECK (latitude BETWEEN -90 AND 90),
 ADD CONSTRAINT park_longitude_valid CHECK (longitude BETWEEN -180 AND 180);
ALTER TABLE public.visitation
 ADD CONSTRAINT visitation_month_valid CHECK (month BETWEEN 1 AND 12),
 ADD CONSTRAINT visitation_year_valid CHECK (year BETWEEN 1 AND 9999),
 ADD CONSTRAINT visitation_count_valid CHECK (recreation_visits>=0);
ALTER TABLE public.weather
 ADD CONSTRAINT weather_month_valid CHECK (month BETWEEN 1 AND 12),
 ADD CONSTRAINT weather_year_valid CHECK (year BETWEEN 1 AND 9999),
 ADD CONSTRAINT weather_temperature_finite CHECK (avg_temp_c>'-Infinity'::float8 AND avg_temp_c<'Infinity'::float8),
 ADD CONSTRAINT weather_precipitation_valid CHECK (total_precip_mm>=0 AND total_precip_mm<'Infinity'::float8),
 ADD CONSTRAINT weather_snowfall_valid CHECK (total_snowfall_cm>=0 AND total_snowfall_cm<'Infinity'::float8);
COMMIT;
