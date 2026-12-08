"""Build clean Parquet tables from the downloaded Cricsheet IPL JSON files.

Usage:
    python -m pitchiq.data.build

Outputs (in data/processed/):
    matches, innings, deliveries, wickets, players, replacements, venues  (.parquet)
"""

from __future__ import annotations

import csv
import json
import tomllib
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from pitchiq.data import parse

PROJECT_ROOT = Path(__file__).resolve().parents[3]
JSON_DIR = PROJECT_ROOT / "data" / "raw" / "cricsheet_ipl" / "json"
VENUE_REGISTER = PROJECT_ROOT / "data" / "raw" / "cricsheet_register" / "venues.csv"
TEAM_MAP = PROJECT_ROOT / "configs" / "team_franchises.csv"
SPLITS = PROJECT_ROOT / "configs" / "splits.toml"
OUT_DIR = PROJECT_ROOT / "data" / "processed"


def load_team_map(path: Path = TEAM_MAP) -> dict[str, str]:
    with path.open(encoding="utf-8") as fh:
        return {row["team_name"]: row["franchise"] for row in csv.DictReader(fh)}


def load_splits(path: Path = SPLITS) -> dict:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def assign_split(season: int, splits: dict) -> str:
    for name, (start, end) in splits["splits"].items():
        if start <= season <= end:
            return name
    return "unassigned"


def parse_all(json_dir: Path = JSON_DIR) -> dict[str, pd.DataFrame]:
    tables: dict[str, list] = {k: [] for k in
                               ("matches", "innings", "deliveries", "wickets", "players", "replacements")}
    for path in tqdm(sorted(json_dir.glob("*.json")), desc="Parsing matches"):
        data = json.loads(path.read_text(encoding="utf-8"))
        mid = parse.match_id_from_path(path.name)
        tables["matches"].append(parse.parse_match(mid, data))
        inns, dels, wkts = parse.parse_innings_and_deliveries(mid, data)
        tables["innings"] += inns
        tables["deliveries"] += dels
        tables["wickets"] += wkts
        tables["players"] += parse.parse_players(mid, data)
        tables["replacements"] += parse.parse_replacements(mid, data)
    return {k: pd.DataFrame(v) for k, v in tables.items()}


def enrich(tables: dict[str, pd.DataFrame], team_map: dict[str, str], splits: dict,
           venue_register: Path = VENUE_REGISTER) -> dict[str, pd.DataFrame]:
    m = tables["matches"]

    unknown = (set(m.team1) | set(m.team2)) - set(team_map)
    if unknown:
        raise ValueError(f"Teams missing from {TEAM_MAP.name}: {sorted(unknown)}")
    for col in ("team1", "team2", "toss_winner", "winner"):
        m[f"{col}_franchise"] = m[col].map(team_map)

    register = pd.read_csv(venue_register, dtype=str)[["identifier", "name"]]
    register = register.rename(columns={"identifier": "venue_id", "name": "venue_name"})
    m = m.merge(register, on="venue_id", how="left")

    m["date"] = pd.to_datetime(m["date"])
    m["impact_player_era"] = m["season"] >= splits["eras"]["impact_player_from"]
    m["split"] = m["season"].map(lambda s: assign_split(s, splits))
    m = m.sort_values(["date", "match_id"]).reset_index(drop=True)
    tables["matches"] = m

    for name in ("innings", "deliveries"):
        t = tables[name]
        t["batting_franchise"] = t["batting_team"].map(team_map)
        t["bowling_franchise"] = t["bowling_team"].map(team_map)
    tables["players"]["franchise"] = tables["players"]["team"].map(team_map)

    venues = (
        m.groupby("venue_id")
        .agg(venue_name=("venue_name", "first"),
             city=("city", lambda s: s.mode().iloc[0] if s.notna().any() else None),
             matches=("match_id", "count"),
             first_season=("season", "min"),
             last_season=("season", "max"),
             names_in_data=("venue_name_raw", lambda s: "; ".join(sorted(set(s)))))
        .reset_index()
        .sort_values("matches", ascending=False)
    )
    tables["venues"] = venues
    return tables


def write(tables: dict[str, pd.DataFrame], out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_parquet(out_dir / f"{name}.parquet", index=False)


def main() -> None:
    tables = enrich(parse_all(), load_team_map(), load_splits())
    write(tables)
    for name, df in tables.items():
        print(f"{name:13s} {len(df):>8,} rows")


if __name__ == "__main__":
    main()
