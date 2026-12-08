"""Parse Cricsheet JSON (format 1.3.x) match files into flat records.

Each function takes the decoded JSON of one match and returns plain dicts, so the logic can be
tested without touching the file system.

Conventions
-----------
* ``over`` is 0-based, as in Cricsheet (over 0 is the first over).
* ``innings_no`` is 1-based. Super-over innings are kept but flagged with ``is_super_over``.
* A delivery is a legal ball unless it is a wide or a no-ball.
* Phases: ``powerplay`` comes from the innings' recorded mandatory powerplay; ``death`` is the
  last five overs of the innings' over limit; everything else is ``middle``.
"""

from __future__ import annotations

import math
from typing import Any

# Dismissal kinds credited to the bowler.
BOWLER_WICKET_KINDS = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
# Kinds that do not count as a team wicket.
NON_DISMISSAL_KINDS = {"retired hurt"}

DEATH_OVERS = 5


def match_id_from_path(name: str) -> str:
    """Cricsheet file names are ``<match_id>.json``."""
    return name.rsplit("/", 1)[-1].rsplit("\\", 1)[-1].removesuffix(".json")


def parse_match(match_id: str, data: dict[str, Any]) -> dict[str, Any]:
    """Return one row for the matches table."""
    info = data["info"]
    outcome = info.get("outcome", {})
    by = outcome.get("by", {})
    venue_ids = info.get("registry", {}).get("venues", {})
    team1, team2 = info["teams"]

    if "winner" in outcome:
        result = "win"
    else:
        result = outcome.get("result", "unknown")  # "tie" or "no result"

    # A reduced-overs match shows up as a second-innings target below the full allocation.
    overs_limit = info.get("overs", 20)
    target_overs = None
    for inn in data.get("innings", []):
        if not inn.get("super_over") and "target" in inn:
            target_overs = inn["target"].get("overs")
            break

    return {
        "match_id": match_id,
        "date": info["dates"][0],
        "match_days": len(info["dates"]),
        "season": int(info["dates"][0][:4]),
        "season_label": str(info["season"]),
        "stage": info.get("event", {}).get("stage"),
        "match_number": info.get("event", {}).get("match_number"),
        "venue_id": next(iter(venue_ids.values()), None),
        "venue_name_raw": info["venue"],
        "city": info.get("city"),
        "team1": team1,
        "team2": team2,
        "toss_winner": info["toss"]["winner"],
        "toss_decision": info["toss"]["decision"],
        "result": result,
        "winner": outcome.get("winner"),
        "win_by_runs": by.get("runs"),
        "win_by_wickets": by.get("wickets"),
        "method": outcome.get("method"),
        "super_over_winner": outcome.get("eliminator"),
        "overs_limit": overs_limit,
        "target_overs": target_overs,
        "reduced_overs": target_overs is not None and target_overs < overs_limit,
        "player_of_match": ", ".join(info.get("player_of_match", [])) or None,
        "data_version": data.get("meta", {}).get("data_version"),
    }


def overs_to_balls(overs: float) -> int:
    """Cricket overs notation to balls: 9.2 overs = 9 overs and 2 balls = 56 balls."""
    whole = int(overs)
    return whole * 6 + round((overs - whole) * 10)


def _powerplay_last_over(innings: dict[str, Any]) -> int | None:
    """Last 0-based over of the mandatory powerplay, e.g. 'to': 5.7 -> over 5."""
    for pp in innings.get("powerplays", []):
        if pp.get("type") == "mandatory":
            return math.floor(pp["to"])
    return None


def _phase(over: int, pp_last: int | None, overs_limit: float) -> str:
    if pp_last is not None and over <= pp_last:
        return "powerplay"
    # A partial last over (e.g. 9.2 overs) counts as an over: overs 0-9 exist, death is 5-9.
    if over >= math.ceil(overs_limit) - DEATH_OVERS:
        return "death"
    return "middle"


def parse_innings_and_deliveries(
    match_id: str, data: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (innings rows, delivery rows, wicket rows) for one match."""
    info = data["info"]
    teams = info["teams"]
    people = info.get("registry", {}).get("people", {})
    match_overs = info.get("overs", 20)

    innings_rows, delivery_rows, wicket_rows = [], [], []

    for idx, inn in enumerate(data.get("innings", []), start=1):
        batting = inn["team"]
        bowling = teams[1] if batting == teams[0] else teams[0]
        is_super = bool(inn.get("super_over", False))
        target = inn.get("target", {})
        overs_limit = 1 if is_super else (target.get("overs") or match_overs)
        pp_last = None if is_super else _powerplay_last_over(inn)

        runs = wickets = legal_balls = 0
        for ov in inn.get("overs", []):
            over = ov["over"]
            legal_in_over = 0
            for seq, d in enumerate(ov["deliveries"], start=1):
                extras = d.get("extras", {})
                is_legal = "wides" not in extras and "noballs" not in extras
                if is_legal:
                    legal_in_over += 1
                    legal_balls += 1
                dels_wickets = d.get("wickets", [])
                team_wickets = [w for w in dels_wickets if w["kind"] not in NON_DISMISSAL_KINDS]
                runs += d["runs"]["total"]
                wickets += len(team_wickets)

                delivery_rows.append(
                    {
                        "match_id": match_id,
                        "innings_no": idx,
                        "is_super_over": is_super,
                        "batting_team": batting,
                        "bowling_team": bowling,
                        "over": over,
                        "delivery_seq": seq,
                        "legal_ball_in_over": legal_in_over if is_legal else None,
                        "phase": _phase(over, pp_last, overs_limit),
                        "batter": d["batter"],
                        "bowler": d["bowler"],
                        "non_striker": d["non_striker"],
                        "batter_id": people.get(d["batter"]),
                        "bowler_id": people.get(d["bowler"]),
                        "runs_batter": d["runs"]["batter"],
                        "runs_extras": d["runs"]["extras"],
                        "runs_total": d["runs"]["total"],
                        "wides": extras.get("wides", 0),
                        "noballs": extras.get("noballs", 0),
                        "byes": extras.get("byes", 0),
                        "legbyes": extras.get("legbyes", 0),
                        "penalty": extras.get("penalty", 0),
                        "is_legal": is_legal,
                        "is_four": d["runs"]["batter"] == 4 and not d["runs"].get("non_boundary", False),
                        "is_six": d["runs"]["batter"] == 6 and not d["runs"].get("non_boundary", False),
                        "team_wickets": len(team_wickets),
                        "bowler_wickets": sum(w["kind"] in BOWLER_WICKET_KINDS for w in dels_wickets),
                    }
                )
                for w in dels_wickets:
                    wicket_rows.append(
                        {
                            "match_id": match_id,
                            "innings_no": idx,
                            "is_super_over": is_super,
                            "over": over,
                            "delivery_seq": seq,
                            "player_out": w["player_out"],
                            "player_out_id": people.get(w["player_out"]),
                            "kind": w["kind"],
                            "bowler": d["bowler"],
                            "credited_to_bowler": w["kind"] in BOWLER_WICKET_KINDS,
                            "counts_as_team_wicket": w["kind"] not in NON_DISMISSAL_KINDS,
                            "fielders": ", ".join(f.get("name", "") for f in w.get("fielders", [])) or None,
                        }
                    )

        innings_rows.append(
            {
                "match_id": match_id,
                "innings_no": idx,
                "is_super_over": is_super,
                "batting_team": batting,
                "bowling_team": bowling,
                "runs": runs,
                "wickets": wickets,
                "legal_balls": legal_balls,
                "overs_limit": overs_limit,
                "max_legal_balls": overs_to_balls(overs_limit),
                "target_runs": target.get("runs"),
                "target_overs": target.get("overs"),
                "has_miscounted_overs": "miscounted_overs" in inn,
            }
        )

    return innings_rows, delivery_rows, wicket_rows


def parse_players(match_id: str, data: dict[str, Any]) -> list[dict[str, Any]]:
    """Playing XI (plus any listed substitutes) per team."""
    info = data["info"]
    people = info.get("registry", {}).get("people", {})
    return [
        {"match_id": match_id, "team": team, "player": name, "player_id": people.get(name)}
        for team, names in info.get("players", {}).items()
        for name in names
    ]


def parse_replacements(match_id: str, data: dict[str, Any]) -> list[dict[str, Any]]:
    """Substitutions recorded on deliveries (impact player, concussion, injury)."""
    rows = []
    for idx, inn in enumerate(data.get("innings", []), start=1):
        for ov in inn.get("overs", []):
            for d in ov["deliveries"]:
                for kind, items in d.get("replacements", {}).items():
                    for r in items:
                        rows.append(
                            {
                                "match_id": match_id,
                                "innings_no": idx,
                                "over": ov["over"],
                                "replacement_type": kind,
                                "team": r.get("team"),
                                "player_in": r.get("in"),
                                "player_out": r.get("out"),
                                "role": r.get("role"),
                                "reason": r.get("reason"),
                            }
                        )
    return rows
