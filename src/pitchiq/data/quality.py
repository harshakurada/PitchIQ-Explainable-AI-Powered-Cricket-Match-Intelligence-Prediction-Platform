"""Integrity checks and a Markdown data-quality report for the processed IPL tables.

Usage:
    python -m pitchiq.data.quality

Every number in the generated report is computed from data/processed at run time.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PROCESSED = PROJECT_ROOT / "data" / "processed"
MANIFEST = PROJECT_ROOT / "data" / "raw" / "cricsheet_ipl" / "manifest.json"
REPORT = PROJECT_ROOT / "docs" / "data_quality_report.md"

TABLES = ("matches", "innings", "deliveries", "wickets", "players", "replacements", "venues")


def load(processed: Path = PROCESSED) -> dict[str, pd.DataFrame]:
    return {t: pd.read_parquet(processed / f"{t}.parquet") for t in TABLES}


def main_innings(innings: pd.DataFrame) -> pd.DataFrame:
    """First and second innings only (no super overs), one row per match."""
    reg = innings[~innings.is_super_over]
    first = reg[reg.innings_no == 1].set_index("match_id")
    second = reg[reg.innings_no == 2].set_index("match_id")
    return first.add_suffix("_1").join(second.add_suffix("_2"), how="left")


def run_checks(t: dict[str, pd.DataFrame]) -> list[dict]:
    """Each check returns name, number of failing rows, and a few example match ids."""
    m, inn, d, p = t["matches"], t["innings"], t["deliveries"], t["players"]
    both = main_innings(inn).join(m.set_index("match_id"))
    checks = []

    def add(name: str, mask: pd.Series, note: str = "") -> None:
        ids = list(mask[mask].index[:5]) if mask.any() else []
        checks.append({"check": name, "failures": int(mask.sum()), "examples": ids, "note": note})

    m_idx = m.set_index("match_id")
    add("Match has an official venue ID", m_idx.venue_id.isna())
    add("Venue ID found in Cricsheet Venue Register", m_idx.venue_name.isna())
    add("Teams mapped to a franchise", m_idx.team1_franchise.isna() | m_idx.team2_franchise.isna())

    played = both.dropna(subset=["runs_2"])
    no_dl = played[played.method.isna()]
    add("Target = first-innings runs + 1 (matches without D/L)",
        no_dl.target_runs_2 != no_dl.runs_1 + 1)

    by_runs = played[played.win_by_runs.notna() & played.method.isna()]
    add("Win by runs: winner batted first and margin matches scores",
        (by_runs.winner != by_runs.batting_team_1) | (by_runs.runs_1 - by_runs.runs_2 != by_runs.win_by_runs))

    by_wkts = played[played.win_by_wickets.notna() & played.method.isna()]
    add("Win by wickets: winner batted second and reached the target",
        (by_wkts.winner != by_wkts.batting_team_2) | (by_wkts.runs_2 < by_wkts.target_runs_2)
        | (10 - by_wkts.wickets_2 != by_wkts.win_by_wickets),
        "Margin check assumes 10 wickets available")

    reg = inn[~inn.is_super_over].set_index(["match_id", "innings_no"])
    add("Legal balls within over limit (innings without umpire miscount)",
        (reg.legal_balls > reg.max_legal_balls) & ~reg.has_miscounted_overs,
        "Innings with a source-flagged miscounted over (e.g. a 7-ball over) are allowed")
    add("Wickets at most 10", reg.wickets > 10)

    add("Innings runs equal sum of deliveries",
        reg.runs != d[~d.is_super_over].groupby(["match_id", "innings_no"]).runs_total.sum().reindex(reg.index))

    add("Batter has a Cricsheet person ID", d.batter_id.isna())
    add("Player has a Cricsheet person ID", p.player_id.isna())
    return checks


def build_report(t: dict[str, pd.DataFrame], checks: list[dict]) -> str:
    m, inn, d, v = t["matches"], t["innings"], t["deliveries"], t["venues"]
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    both = main_innings(inn).join(m.set_index("match_id"))
    out = []
    w = out.append

    w("# Data Quality Report: Cricsheet IPL\n")
    w(f"Generated {date.today().isoformat()} by `python -m pitchiq.data.quality`. "
      "All figures are computed from `data/processed/`.\n")
    if manifest:
        w(f"- Source: {manifest['source']}")
        w(f"- Downloaded (UTC): {manifest['downloaded_at_utc']}")
        w(f"- Archive SHA-256: `{manifest['zip_sha256']}`")
        w(f"- Licence: {manifest['licence']}\n")

    w("## Table sizes\n")
    w("| Table | Rows |\n|---|---:|")
    for name in TABLES:
        w(f"| {name} | {len(t[name]):,} |")

    w("\n## Coverage by season\n")
    per = m.groupby("season").agg(
        matches=("match_id", "count"),
        no_result=("result", lambda s: (s == "no result").sum()),
        ties=("result", lambda s: (s == "tie").sum()),
        dl=("method", lambda s: s.notna().sum()),
        reduced=("reduced_overs", "sum"),
        split=("split", "first"),
    )
    first_inn = both[both.method.isna() & ~both.reduced_overs.astype(bool)].groupby("season").runs_1.mean()
    per["avg_1st_inns"] = first_inn.round(1)
    w("| Season | Matches | No result | Ties | D/L | Reduced overs | Avg 1st-innings runs* | Split |")
    w("|---|---:|---:|---:|---:|---:|---:|---|")
    for s, r in per.iterrows():
        w(f"| {s} | {r.matches} | {r.no_result} | {r.ties} | {r.dl} | {r.reduced} | {r.avg_1st_inns} | {r.split} |")
    w("\n*Full 20-over matches without D/L only.\n")

    w("## Splits (chronological)\n")
    w("| Split | Seasons | Matches |\n|---|---|---:|")
    for name, g in m.groupby("split", sort=False):
        w(f"| {name} | {g.season.min()}–{g.season.max()} | {len(g)} |")

    w("\n## Results\n")
    w(f"- Matches with no innings played: {int(both.runs_1.isna().sum())}")
    w(f"- Matches with only one innings: {int((both.runs_1.notna() & both.runs_2.isna()).sum())}")
    w(f"- Super-over innings: {int(inn.is_super_over.sum())} "
      f"(in {inn[inn.is_super_over].match_id.nunique()} matches)")
    w(f"- Matches played over more than one date (e.g. reserve day): {int((m.match_days > 1).sum())} "
      "(dated by their first day)")
    toss = m.toss_decision.value_counts()
    w(f"- Toss decisions: " + ", ".join(f"{k} {v}" for k, v in toss.items()))
    w(f"- Innings flagged with miscounted overs (umpire error in source): "
      f"{int(inn.has_miscounted_overs.sum())}")
    w(f"- Matches with a missing city field: {int(m.city.isna().sum())} "
      "(venue ID is present for all; city can be taken from the venue)")

    w("\n## Venues\n")
    w("Official venue IDs from the Cricsheet Venue Register merge renamed grounds "
      "(e.g. different historical names of the same stadium).\n")
    w("| Venue | Matches | Seasons | Names in raw data |\n|---|---:|---|---|")
    for _, r in v.iterrows():
        w(f"| {r.venue_name} | {r.matches} | {r.first_season}–{r.last_season} | {r.names_in_data} |")

    w("\n## Integrity checks\n")
    w("| Check | Failures | Examples | Note |\n|---|---:|---|---|")
    for c in checks:
        w(f"| {c['check']} | {c['failures']} | {', '.join(map(str, c['examples']))} | {c['note']} |")
    w("")
    return "\n".join(out)


def main() -> None:
    tables = load()
    checks = run_checks(tables)
    REPORT.write_text(build_report(tables, checks), encoding="utf-8")
    for c in checks:
        print(f"{c['failures']:>6}  {c['check']}  {c['examples']}")
    print(f"Report written to {REPORT}")


if __name__ == "__main__":
    main()
