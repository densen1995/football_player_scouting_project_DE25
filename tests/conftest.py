"""The dashboard imports its modules as `from utils.stats import, 
The tests live outside dashboard/ so theyare not deployed with the Databricks App."""


import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dashboard"))


def player_row(**values):
    """One row like mart_player_scouting. Only the important values for the tests"""
    row = {
        "player_id": 1,
        "player_name": "J. Bellingham",
        "full_name": "Jude Victor William Bellingham",
        "season": 2025,
        "season_label": "2025/26",
        "team_id": 10,
        "team_name": "Real Madrid",
        "league_name": "La Liga",
        "region": "Europe",
        "position": "Midfielder",
        "age": 22,
        "appearances": 10,
        "minutes_played": 900,
        "goals": 0,
        "assists": 0,
        "passes": 0,
        "accurate_passes": None,
        "key_passes": 0,
        "tackles": 0,
        "successful_dribbles": 0,
        "rating": None,
        "pass_accuracy_pct": None,
        "development_trend": "Stable",
    }
    row.update(values)
    return row


@pytest.fixture
def make_players():
    """make_players(dict, dict, ...) -> DataFrame with one row per dict."""
    def make(*rows):
        return pd.DataFrame([player_row(**row) for row in rows])
    return make
