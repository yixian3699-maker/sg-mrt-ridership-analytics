"""
Populates dim_station and station_line from LTA's static reference datasets.

Unlike the monthly ridership pipeline (ingest -> clean -> load), this runs
on demand: station metadata changes only when the network does. Re-run it
after downloading newer reference files, or when new station codes start
appearing in the ridership feed.

Sources (both from https://datamall.lta.gov.sg/content/datamall/en/static-data.html,
downloaded into data/reference/):
  - "Train Station Codes and Chinese Names" (.xls) -> station code, name, line
  - "Train Station" (shapefile)                    -> station footprint polygons

Neither file carries coordinates and codes together, so this script stitches
them: the xls maps code -> name, and the shapefile maps name -> location.

Run after src/load.py. This script reads the station codes from
fact_station_volume, so that table must already be populated.
"""

import os
import re
import sys
from pathlib import Path

import pandas as pd
import shapefile
from dotenv import load_dotenv
from pyproj import Transformer
from sqlalchemy import create_engine, text

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DIR = PROJECT_ROOT / "data" / "reference"
STATION_CODES_XLS = REFERENCE_DIR / "TrainStationCodes" / "Train Station Codes and Chinese Names.xls"
STATION_SHAPEFILE = REFERENCE_DIR / "TrainStation" / "TrainStation_Mar2026" / "RapidTransitSystemStation.shp"

# Circle Line Stage 6 opened 12 Jul 2026, after both reference files were
# published, so these five codes resolve from neither. CC33/CC34 are not new
# stations: they are Marina Bay and Bayfront renumbered from CE2/CE1, which
# is why the .xls still lists those under the retired "Circle Line Extension".
# Coordinates verified against OneMap (Singapore Land Authority).
CCL6_PATCH = {
    "CC30": ("Keppel", "Circle Line", 1.269772, 103.830031),
    "CC31": ("Cantonment", "Circle Line", 1.272872, 103.837062),
    "CC32": ("Prince Edward Road", "Circle Line", 1.273157, 103.847097),
    "CC33": ("Marina Bay", "Circle Line", 1.276251, 103.855447),
    "CC34": ("Bayfront", "Circle Line", 1.281874, 103.859080),
}

UPSERT_STATION = text(
    """
    INSERT INTO dim_station (station_code, station_name, is_interchange, lat, lon)
    VALUES (:station_code, :station_name, :is_interchange, :lat, :lon)
    ON CONFLICT (station_code) DO UPDATE SET
        station_name   = EXCLUDED.station_name,
        is_interchange = EXCLUDED.is_interchange,
        lat            = EXCLUDED.lat,
        lon            = EXCLUDED.lon;
    """
)

DELETE_STATION_LINES = text("DELETE FROM station_line WHERE station_code = :station_code")

INSERT_STATION_LINE = text(
    "INSERT INTO station_line (station_code, line) VALUES (:station_code, :line)"
)


def normalise_station_name(name: str) -> str:
    """'BISHAN MRT STATION' -> 'BISHAN', so the two source files can be joined."""
    return re.sub(r"\s+(MRT|LRT)\s+STATION$", "", str(name).strip().upper())


def load_code_lookup() -> dict[str, tuple[str, str]]:
    """Map each single station code to (station_name, line) from the .xls.

    The file holds one row per station-per-line, so an interchange appears
    several times under different codes -- NS17 and CC15 are both Bishan.
    """
    df = pd.read_excel(STATION_CODES_XLS)

    lookup: dict[str, tuple[str, str]] = {}
    for row in df.itertuples(index=False):
        code = str(row.stn_code).strip().upper()
        # LTA pads several of these with trailing spaces.
        lookup[code] = (str(row.mrt_station_english).strip(), str(row.mrt_line_english).strip())

    for code, (name, line, _lat, _lon) in CCL6_PATCH.items():
        lookup[code] = (name, line)

    return lookup


def load_point_lookup() -> dict[str, tuple[float, float]]:
    """Map normalised station name -> (lat, lon) from the shapefile."""
    reader = shapefile.Reader(str(STATION_SHAPEFILE))
    # Build the transformer once; it is expensive to construct per record.
    # always_xy keeps the argument order as (x, y) -> (lon, lat); without it
    # pyproj follows EPSG:4326's official lat/lon axis order and silently
    # returns the pair reversed.
    to_wgs84 = Transformer.from_crs("EPSG:3414", "EPSG:4326", always_xy=True)

    collected: dict[str, list[tuple[float, float]]] = {}
    for record in reader.shapeRecords():
        name = normalise_station_name(record.record.as_dict()["STN_NAM_DE"])
        if not name:
            continue

        # These are footprint polygons, not points. The bounding-box centre is
        # used rather than averaging the vertices, because vertex density along
        # a footprint's edges is uneven and would skew the average toward
        # whichever side happens to be drawn in more detail.
        xmin, ymin, xmax, ymax = record.shape.bbox
        lon, lat = to_wgs84.transform((xmin + xmax) / 2, (ymin + ymax) / 2)
        collected.setdefault(name, []).append((lat, lon))

    # Interchanges get one polygon per platform (Marina Bay has four), all
    # within a few tens of metres, so a plain average is close enough.
    return {
        name: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        for name, pts in collected.items()
    }


def resolve_station(
    station_code: str,
    code_lookup: dict[str, tuple[str, str]],
    point_lookup: dict[str, tuple[float, float]],
) -> dict:
    """Turn one ridership station code into a dim_station row plus its lines.

    The ridership feed identifies an interchange by a single combined code
    ('NS17/CC15'), which is what dim_station is keyed on, so every line for
    that station hangs off the combined code rather than its parts.
    """
    parts = [part.strip().upper() for part in station_code.split("/")]
    resolved = [code_lookup[part] for part in parts if part in code_lookup]

    # Parts of a combined code always agree on the station name, so the first
    # resolvable one wins.
    station_name = resolved[0][0] if resolved else None

    lines: list[str] = []
    for _name, line in resolved:
        if line not in lines:
            lines.append(line)

    lat = lon = None
    if station_name:
        point = point_lookup.get(normalise_station_name(station_name))
        if point:
            lat, lon = point

    # Stations too new for the shapefile fall back to their patched coordinates.
    if lat is None:
        for part in parts:
            if part in CCL6_PATCH:
                _name, _line, lat, lon = CCL6_PATCH[part]
                break

    return {
        "station_code": station_code,
        "station_name": station_name,
        "is_interchange": len(parts) > 1,
        "lat": lat,
        "lon": lon,
        "lines": lines,
        "unresolved_parts": [part for part in parts if part not in code_lookup],
    }


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    for path in (STATION_CODES_XLS, STATION_SHAPEFILE):
        if not path.exists():
            print(
                f"{path} not found. Download the static reference datasets from "
                "LTA DataMall into data/reference/ first.",
                file=sys.stderr,
            )
            sys.exit(1)

    print("Reading reference files...")
    code_lookup = load_code_lookup()
    point_lookup = load_point_lookup()
    print(f"  {len(code_lookup)} station codes, {len(point_lookup)} located stations")

    engine = create_engine(database_url)
    with engine.begin() as conn:
        station_codes = conn.execute(
            text("SELECT DISTINCT station_code FROM fact_station_volume ORDER BY station_code")
        ).scalars().all()

        if not station_codes:
            print("fact_station_volume is empty. Run src/load.py first.", file=sys.stderr)
            sys.exit(1)

        print(f"Resolving {len(station_codes)} station codes...")
        missing_name, missing_point, unresolved_parts = [], [], set()

        for station_code in station_codes:
            station = resolve_station(station_code, code_lookup, point_lookup)

            if station["station_name"] is None:
                missing_name.append(station_code)
                # station_name is NOT NULL, so fall back to the code itself.
                station["station_name"] = station_code
            if station["lat"] is None:
                missing_point.append(station_code)
            unresolved_parts.update(station["unresolved_parts"])

            conn.execute(UPSERT_STATION, {k: station[k] for k in
                                          ("station_code", "station_name", "is_interchange", "lat", "lon")})

            # Replace rather than upsert, so a station losing a line (or being
            # renumbered) doesn't leave a stale pairing behind.
            conn.execute(DELETE_STATION_LINES, {"station_code": station_code})
            for line in station["lines"]:
                conn.execute(INSERT_STATION_LINE, {"station_code": station_code, "line": line})

    print("Done.")
    if unresolved_parts:
        print(f"  {len(unresolved_parts)} code(s) absent from the reference data: "
              f"{', '.join(sorted(unresolved_parts))}")
        print("  These are usually stations that opened after the reference files were published.")
    if missing_name:
        print(f"  {len(missing_name)} station(s) kept their code as a placeholder name: "
              f"{', '.join(missing_name)}")
    if missing_point:
        print(f"  {len(missing_point)} station(s) have no coordinates: {', '.join(missing_point)}")


if __name__ == "__main__":
    main()
