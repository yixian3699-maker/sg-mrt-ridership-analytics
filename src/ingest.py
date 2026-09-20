"""
Pulls monthly Passenger Volume by Train Stations data from LTA DataMall.

LTA's flow is two steps:
  1. Call the PV/Train endpoint with your account key (and optionally a
     Date=YYYYMM param). It replies with a JSON payload containing a
     download link to the actual CSV.
  2. That link is only valid for ~5 minutes, so download it immediately.

LTA only exposes a rolling window of the last few months through this
endpoint, there is no way to backfill years of history here. That's why
this script is meant to be run monthly (see .github/workflows/monthly_pull.yml)
rather than run once: each run archives one more month into data/raw/
before it falls out of LTA's window.

Usage:
    python src/ingest.py                # latest available month
    python src/ingest.py --date 202508  # a specific month, if still in window
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

LTA_BASE_URL = "https://datamall2.mytransport.sg/ltaodataservice"
PV_TRAIN_ENDPOINT = f"{LTA_BASE_URL}/PV/Train"

RAW_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def get_download_link(account_key: str, date: str | None = None) -> str:
    """Ask LTA DataMall for this month's download link.

    date, if given, is 'YYYYMM'. LTA only accepts dates within roughly the
    last 3 months; anything older returns an empty result.
    """
    headers = {"AccountKey": account_key, "accept": "application/json"}
    params = {"Date": date} if date else {}

    resp = requests.get(PV_TRAIN_ENDPOINT, headers=headers, params=params, timeout=30)
    resp.raise_for_status()
    payload = resp.json()

    values = payload.get("value", [])
    if not values:
        raise RuntimeError(
            f"LTA returned no download link for date={date!r}. "
            "This usually means the month is outside the ~3 month rolling "
            "window, or the account key is invalid."
        )
    return values[0]["Link"]


def download_csv(link: str, dest_path: Path) -> None:
    """Download the CSV from the (short-lived) link LTA gave us."""
    resp = requests.get(link, timeout=60)
    resp.raise_for_status()
    dest_path.write_bytes(resp.content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date",
        help="Month to pull, as YYYYMM (e.g. 202508). Defaults to LTA's latest available month.",
        default=None,
    )
    args = parser.parse_args()

    account_key = os.getenv("LTA_ACCOUNT_KEY")
    if not account_key or account_key == "your_account_key_here":
        print(
            "LTA_ACCOUNT_KEY is not set. Copy .env.example to .env and fill it in.",
            file=sys.stderr,
        )
        sys.exit(1)

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Requesting download link for date={args.date or '(latest)'}...")
    link = get_download_link(account_key, args.date)

    # Name the file by the requested month if we know it, otherwise today's
    # pull date, so re-running the script doesn't silently overwrite a
    # different month's data.
    label = args.date or datetime.now().strftime("%Y%m")
    dest_path = RAW_DATA_DIR / f"pv_train_{label}.csv"

    print(f"Downloading to {dest_path}...")
    download_csv(link, dest_path)

    print(f"Done. Saved {dest_path.stat().st_size:,} bytes to {dest_path}")


if __name__ == "__main__":
    main()
