"""Download IPL ball-by-ball JSON data and the Venue Register from Cricsheet.

Cricsheet JSON match data is licensed under the Open Data Commons Attribution License
(https://cricsheet.org/licensing/). See DATA_SOURCES.md.

Usage:
    python -m pitchiq.data.download
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

CRICSHEET_IPL_URL = "https://cricsheet.org/downloads/ipl_male_json.zip"
PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "cricsheet_ipl"
VENUE_REGISTER_URL = "https://cricsheet.org/register/"
REGISTER_DIR = PROJECT_ROOT / "data" / "raw" / "cricsheet_register"


def download(url: str = CRICSHEET_IPL_URL, raw_dir: Path = RAW_DIR) -> Path:
    """Download and extract the Cricsheet IPL archive; write a manifest. Returns the JSON folder."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_path = raw_dir / "ipl_male_json.zip"

    response = requests.get(url, timeout=120)
    response.raise_for_status()
    zip_path.write_bytes(response.content)

    json_dir = raw_dir / "json"
    json_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(json_dir)

    n_matches = len(list(json_dir.glob("*.json")))
    manifest = {
        "source": url,
        "licence": "Open Data Commons Attribution License (ODC-BY) - https://cricsheet.org/licensing/",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "zip_sha256": hashlib.sha256(response.content).hexdigest(),
        "match_files": n_matches,
    }
    (raw_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return json_dir


def download_venue_register(raw_dir: Path = REGISTER_DIR) -> Path:
    """Download Cricsheet's Venue Register (official venue IDs and alternative names)."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in ("venues.csv", "venue_names.csv"):
        response = requests.get(VENUE_REGISTER_URL + name, timeout=60)
        response.raise_for_status()
        (raw_dir / name).write_bytes(response.content)
    return raw_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=CRICSHEET_IPL_URL)
    args = parser.parse_args()
    download_venue_register()
    json_dir = download(args.url)
    manifest = json.loads((json_dir.parent / "manifest.json").read_text(encoding="utf-8"))
    print(f"Downloaded {manifest['match_files']} match files to {json_dir}")


if __name__ == "__main__":
    main()
