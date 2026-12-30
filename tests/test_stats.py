"""Tests for the calculations in dashboard/utils/stats.py.

Each test is one known case with an answer that can be checked by hand.
"""

from utils.stats import calculate_career_totals, season_trend


# ---------- Per 90 minutes ----------

def test_per_90_two_clubs_in_one_season_is_calculated_from_sums(make_players):
    # 5 goals in 900 minutes at club A, 0 goals in 90 minutes at club B.
    # Right: 5 / 990 * 90 = 0.45. Wrong (average of 0.50 and 0.00): 0.25.
    history = make_players(
        {"team_id": 10, "minutes_played": 900, "goals": 5},
        {"team_id": 20, "minutes_played": 90, "goals": 0},
    )
    trend = season_trend(history)
    assert len(trend) == 1
    assert trend.loc[0, "goals_per_90"] == 0.45

    totals = calculate_career_totals(history)
    assert totals["goals_per_90"] == 0.45
    assert totals["clubs"] == 2


def test_per_90_with_zero_minutes_is_empty_not_an_error(make_players):
    history = make_players({"minutes_played": 0, "goals": 0})
    assert calculate_career_totals(history)["goals_per_90"] is None
    assert season_trend(history)["goals_per_90"].isna().all()


def test_season_trend_has_one_row_per_season(make_players):
    history = make_players(
        {"season": 2024, "minutes_played": 1800, "goals": 4},
        {"season": 2025, "minutes_played": 900, "goals": 5},
        {"season": 2025, "team_id": 20, "minutes_played": 900, "goals": 1},
    )
    trend = season_trend(history)
    assert list(trend["season"]) == ["2024", "2025"]
    assert list(trend["goals"]) == [4, 6]
    assert list(trend["goals_per_90"]) == [0.2, 0.3]


# ---------- Pass accuracy ----------

def test_pass_accuracy_is_weighted_by_passes(make_players):
    # 800 of 1000 (80 %) and 90 of 100 (90 %) -> 890 of 1100 = 80.9 %, not the average 85 %.
    history = make_players(
        {"season": 2024, "passes": 1000, "accurate_passes": 800},
        {"season": 2025, "passes": 100, "accurate_passes": 90},
    )
    assert calculate_career_totals(history)["pass_accuracy_pct"] == 80.9


def test_pass_accuracy_skips_seasons_without_accuracy(make_players):
    # The API has no accuracy for 2022-2024. Those passes must not count as 0 % accurate.
    history = make_players(
        {"season": 2023, "passes": 1300, "accurate_passes": None},
        {"season": 2025, "passes": 773, "accurate_passes": 587},
    )
    totals = calculate_career_totals(history)
    assert totals["pass_accuracy_pct"] == 75.9
    assert totals["passes"] == 2073  # all passes are still counted in the total


def test_pass_accuracy_is_empty_when_unknown(make_players):
    history = make_players({"passes": 500, "accurate_passes": None})
    assert calculate_career_totals(history)["pass_accuracy_pct"] is None


def test_pass_accuracy_never_above_100(make_players):
    history = make_players({"passes": 100, "accurate_passes": 130})
    assert calculate_career_totals(history)["pass_accuracy_pct"] <= 100



# ---------- Rating ----------

def test_rating_is_weighted_by_minutes(make_players):
    # 8.0 over 900 minutes and 6.0 over 100 minutes -> (7200 + 600) / 1000 = 7.8, not the average 7.0.
    history = make_players(
        {"season": 2024, "minutes_played": 900, "rating": 8.0},
        {"season": 2025, "minutes_played": 100, "rating": 6.0},
    )
    assert calculate_career_totals(history)["rating"] == 7.8


def test_rating_ignores_seasons_without_rating(make_players):
    history = make_players(
        {"season": 2024, "minutes_played": 900, "rating": None},
        {"season": 2025, "minutes_played": 100, "rating": 7.0},
    )
    assert calculate_career_totals(history)["rating"] == 7.0


# ---------- Totals ----------

def test_totals_are_sums_and_season_range_is_correct(make_players):
    history = make_players(
        {"season": 2025, "season_label": "2025/26", "appearances": 31, "goals": 10},
        {"season": 2023, "season_label": "2023/24", "appearances": 35, "goals": 16},
    )
    totals = calculate_career_totals(history)
    assert totals["appearances"] == 66
    assert totals["goals"] == 26
    assert totals["seasons"] == 2
    assert totals["first_season"] == "2023/24"
    assert totals["last_season"] == "2025/26"
