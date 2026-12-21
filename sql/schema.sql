-- Singapore MRT Ridership Analytics: schema
-- A simple star schema: dimensions describe what you're measuring by,
-- facts hold the actual volumes.

-- ============================================================
-- Dimensions
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_station (
    station_code    TEXT PRIMARY KEY,   -- e.g. 'NS1', 'EW14'
    station_name    TEXT NOT NULL,
    is_interchange  BOOLEAN DEFAULT FALSE,
    planning_area   TEXT,               -- filled in later from OneMap / URA data
    lat             NUMERIC(9, 6),
    lon             NUMERIC(9, 6)
);


CREATE TABLE IF NOT EXISTS station_line (
    station_code TEXT NOT NULL REFERENCES dim_station(station_code),
    line         TEXT NOT NULL,
    PRIMARY KEY (station_code, line)
);

-- The composite PK above indexes station_code first, so filtering by line
-- alone (e.g. the heat map's "show only Circle Line") can't use it.
CREATE INDEX IF NOT EXISTS idx_station_line_line ON station_line(line);


-- One row per calendar day in the loaded months, filled by src/load.py with
-- public holidays flagged; turns monthly totals into per-day averages.
CREATE TABLE IF NOT EXISTS dim_date (
    date              DATE PRIMARY KEY,
    year              INT NOT NULL,
    month             INT NOT NULL,
    day               INT NOT NULL,
    day_of_week       INT NOT NULL,      -- 0 = Monday .. 6 = Sunday
    is_weekend        BOOLEAN NOT NULL,
    is_public_holiday BOOLEAN DEFAULT FALSE
);

-- ============================================================
-- Facts
-- ============================================================

-- LTA's Passenger Volume by Train Stations feed is monthly, per station,
-- split by DAY_TYPE (WEEKDAY / WEEKENDS/HOLIDAY) and, when available, hour.
-- year_month + station_code + day_type + hour together identify one row.
CREATE TABLE IF NOT EXISTS fact_station_volume (
    id               SERIAL PRIMARY KEY,
    year_month       DATE NOT NULL,          -- first day of the month this row covers
    station_code     TEXT NOT NULL REFERENCES dim_station(station_code),
    day_type         TEXT NOT NULL,          -- 'WEEKDAY' or 'WEEKENDS/HOLIDAY'
    hour             SMALLINT,               -- 0-23, nullable if LTA's feed isn't hourly
    tap_in_volume    BIGINT NOT NULL,
    tap_out_volume   BIGINT NOT NULL,
    loaded_at        TIMESTAMPTZ DEFAULT now(),
    UNIQUE (year_month, station_code, day_type, hour)
);

CREATE INDEX IF NOT EXISTS idx_fsv_station ON fact_station_volume(station_code);
CREATE INDEX IF NOT EXISTS idx_fsv_month   ON fact_station_volume(year_month);

-- Origin-destination volumes. Not populated yet; would replace the net-flow
-- proxy in 06_directional_flow.sql with actual trip pairs.
CREATE TABLE IF NOT EXISTS fact_od_volume (
    id                  SERIAL PRIMARY KEY,
    year_month          DATE NOT NULL,
    origin_station      TEXT NOT NULL REFERENCES dim_station(station_code),
    destination_station TEXT NOT NULL REFERENCES dim_station(station_code),
    day_type            TEXT NOT NULL,
    trip_count          BIGINT NOT NULL,
    loaded_at           TIMESTAMPTZ DEFAULT now(),
    UNIQUE (year_month, origin_station, destination_station, day_type)
);

-- Weather, for later (rainfall vs ridership). Not populated yet.
CREATE TABLE IF NOT EXISTS fact_weather (
    id                 SERIAL PRIMARY KEY,
    date               DATE NOT NULL REFERENCES dim_date(date),
    weather_station_id TEXT NOT NULL,
    rainfall_mm        NUMERIC(6, 2),
    temperature_c      NUMERIC(4, 1),
    humidity_pct       NUMERIC(4, 1),
    UNIQUE (date, weather_station_id)
);

-- ============================================================
-- Station renumbering
-- ============================================================

-- LTA reports volume under whatever code a station had that month. When
-- Circle Line Stage 6 opened on 12 Jul 2026, the Circle Line Extension
-- (CE) was folded into the Circle Line: Bayfront went from CE1/DT16 to
-- CC34/DT16 and Marina Bay from NS27/CE2/TE20 to NS27/CC33/TE20. June
-- uses the old codes, Aug onwards the new ones, and July has both (each
-- covering part of the month). This maps retired codes to current ones.
CREATE TABLE IF NOT EXISTS station_code_alias (
    old_code     TEXT PRIMARY KEY,
    current_code TEXT NOT NULL,
    changed_on   DATE NOT NULL,
    note         TEXT
);

INSERT INTO station_code_alias (old_code, current_code, changed_on, note) VALUES
    ('CE1/DT16',      'CC34/DT16',      '2026-07-12', 'Bayfront: CE1 renumbered CC34 at CCL6 opening'),
    ('NS27/CE2/TE20', 'NS27/CC33/TE20', '2026-07-12', 'Marina Bay: CE2 renumbered CC33 at CCL6 opening')
ON CONFLICT (old_code) DO NOTHING;

-- Analysis views that read through this mapping live in sql/views.sql.
