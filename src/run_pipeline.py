"""Run the whole pipeline with one command.

Order: [ingest] -> clean -> load -> load_station_reference -> analyze

By default ingest is skipped: the raw monthly CSVs are committed in data/raw/,
and ingest needs an LTA_ACCOUNT_KEY. Use --ingest to pull fresh data first.
Stops at the first step that fails.

    python src/run_pipeline.py                    # clean -> load -> reference -> analyze
    python src/run_pipeline.py --ingest           # ingest first (needs LTA key)
    python src/run_pipeline.py --ingest --date 202611
    python src/run_pipeline.py --dry-run          # print the steps, run nothing
"""

import argparse
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent


def build_steps(ingest: bool, date: str | None) -> list[tuple[str, list[str]]]:
    steps = []
    if ingest:
        cmd = ["ingest.py"] + (["--date", date] if date else [])
        steps.append(("ingest", cmd))
    steps += [
        ("clean", ["clean.py"]),
        ("load", ["load.py"]),
        ("load_station_reference", ["load_station_reference.py"]),
        ("analyze", ["analyze.py"]),
    ]
    return steps


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--ingest", action="store_true",
                       help="pull data from LTA DataMall first (needs LTA_ACCOUNT_KEY)")
    group.add_argument("--skip-ingest", action="store_true",
                       help="use the committed raw CSVs (default)")
    parser.add_argument("--date", metavar="YYYYMM",
                        help="month to pass to ingest.py (only with --ingest)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the steps that would run, then exit")
    args = parser.parse_args()

    if args.date and not args.ingest:
        parser.error("--date only applies with --ingest")

    steps = build_steps(args.ingest, args.date)
    total = len(steps)
    for i, (name, cmd) in enumerate(steps, 1):
        full = [sys.executable, str(SRC / cmd[0])] + cmd[1:]
        print(f"[{i}/{total}] {name}: python src/{' '.join(cmd)}", flush=True)
        if args.dry_run:
            continue
        result = subprocess.run(full, cwd=ROOT)
        if result.returncode != 0:
            print(f"\nPipeline stopped: step '{name}' failed "
                  f"(exit code {result.returncode}). Fix it and re-run.",
                  file=sys.stderr)
            sys.exit(result.returncode)

    print("\nDry run only, nothing executed." if args.dry_run
          else "\nPipeline finished. Charts are in reports/.")


if __name__ == "__main__":
    main()
