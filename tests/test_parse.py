"""Unit tests for the Cricsheet parser.

The match below is a minimal hand-written fixture in Cricsheet JSON 1.3 format, used only to test
parsing logic. It is not real match data.
"""

import pytest

from pitchiq.data import parse
from pitchiq.data.build import assign_split


def ball(batter, bowler, runs_batter=0, extras=None, wicket=None, non_boundary=False):
    extras = extras or {}
    d = {
        "batter": batter,
        "bowler": bowler,
        "non_striker": "N",
        "runs": {"batter": runs_batter, "extras": sum(extras.values()),
                 "total": runs_batter + sum(extras.values())},
    }
    if non_boundary:
        d["runs"]["non_boundary"] = True
    if extras:
        d["extras"] = extras
    if wicket:
        d["wickets"] = [wicket]
    return d


@pytest.fixture
def match():
    return {
        "meta": {"data_version": "1.3.0"},
        "info": {
            "dates": ["2024-04-01"],
            "season": "2024",
            "event": {"name": "Indian Premier League", "match_number": 1},
            "overs": 20,
            "teams": ["Team A", "Team B"],
            "toss": {"winner": "Team B", "decision": "field"},
            "outcome": {"winner": "Team A", "by": {"runs": 5}},
            "venue": "Test Ground",
            "city": "Testville",
            "players": {"Team A": ["A1", "A2"], "Team B": ["B1", "B2"]},
            "registry": {"people": {"A1": "p1", "A2": "p2", "B1": "p3", "B2": "p4"},
                         "venues": {"Test Ground": "v1"}},
        },
        "innings": [
            {
                "team": "Team A",
                "powerplays": [{"from": 0.1, "to": 5.6, "type": "mandatory"}],
                "overs": [
                    {"over": 0, "deliveries": [
                        ball("A1", "B1", 4),
                        ball("A1", "B1", 0, {"wides": 1}),
                        ball("A1", "B1", 6),
                        ball("A1", "B1", 4, non_boundary=True),
                        ball("A1", "B1", 0, wicket={"player_out": "A1", "kind": "bowled"}),
                    ]},
                    {"over": 16, "deliveries": [
                        ball("A2", "B2", 0, wicket={"player_out": "A2", "kind": "retired hurt"}),
                        ball("A2", "B2", 0, {"noballs": 1}),
                    ]},
                ],
            },
            {
                "team": "Team B",
                "target": {"overs": 20, "runs": 17},
                "overs": [{"over": 7, "deliveries": [
                    ball("B1", "A1", 1),
                    ball("B2", "A1", 0, wicket={"player_out": "B2", "kind": "run out",
                                                 "fielders": [{"name": "A2"}]}),
                ]}],
            },
        ],
    }


def test_parse_match_fields(match):
    row = parse.parse_match("123", match)
    assert row["season"] == 2024
    assert row["venue_id"] == "v1"
    assert row["result"] == "win" and row["winner"] == "Team A" and row["win_by_runs"] == 5
    assert row["reduced_overs"] is False


def test_innings_totals_and_wickets(match):
    innings, deliveries, wickets = parse.parse_innings_and_deliveries("123", match)
    first, second = innings
    assert first["runs"] == 4 + 1 + 6 + 4 + 0 + 0 + 1
    assert first["wickets"] == 1          # retired hurt is not a team wicket
    assert first["legal_balls"] == 5      # wide and no-ball are not legal
    assert second["bowling_team"] == "Team A"
    assert second["target_runs"] == 17
    assert len(wickets) == 3
    run_out = [w for w in wickets if w["kind"] == "run out"][0]
    assert run_out["credited_to_bowler"] is False and run_out["fielders"] == "A2"


def test_delivery_flags_and_phases(match):
    _, deliveries, _ = parse.parse_innings_and_deliveries("123", match)
    d = deliveries
    assert d[0]["is_four"] and d[2]["is_six"]
    assert not d[3]["is_four"]            # four runs, but not a boundary
    assert d[1]["is_legal"] is False and d[1]["legal_ball_in_over"] is None
    assert d[2]["legal_ball_in_over"] == 2
    assert d[0]["phase"] == "powerplay"
    assert d[5]["phase"] == "death"
    assert d[7]["phase"] == "middle"      # second innings has no powerplay recorded, over 7
    assert d[4]["bowler_wickets"] == 1 and d[5]["bowler_wickets"] == 0


@pytest.mark.parametrize("overs,balls", [(20, 120), (9.2, 56), (5, 30), (0.4, 4)])
def test_overs_to_balls(overs, balls):
    assert parse.overs_to_balls(overs) == balls


def test_death_phase_in_reduced_innings():
    # 9.2-over innings: overs 0-9 exist, death overs are 5-9.
    assert parse._phase(5, 2, 9.2) == "death"
    assert parse._phase(4, 2, 9.2) == "middle"


def test_players(match):
    players = parse.parse_players("123", match)
    assert {p["player_id"] for p in players} == {"p1", "p2", "p3", "p4"}


def test_assign_split():
    splits = {"splits": {"train": [2008, 2023], "validation": [2024, 2024], "test": [2025, 2026]}}
    assert assign_split(2008, splits) == "train"
    assert assign_split(2024, splits) == "validation"
    assert assign_split(2026, splits) == "test"
    assert assign_split(2030, splits) == "unassigned"
