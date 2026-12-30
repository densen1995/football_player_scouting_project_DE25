"""Tests for the player search in dashboard/utils/filters.py."""

from utils.filters import SearchFilters, filter_players, matches_name
from utils.formatting import simplify


# ---------- Name search ----------

def test_first_name_finds_player_with_short_api_name(make_players):
    players = make_players({"player_name": "J. Bellingham", "full_name": "Jude Victor William Bellingham"})
    for search in ["Jude", "jude bellingham", "Bellingham", "J. Bell"]:
        assert matches_name(players, search).all(), search


def test_search_ignores_accents_and_case(make_players):
    players = make_players({"player_name": "K. Mbappé", "full_name": "Kylian Mbappé Lottin"})
    assert matches_name(players, "MBAPPE").all()
    assert simplify("Mbappé") == "mbappe"


def test_every_word_must_match(make_players):
    players = make_players({"player_name": "J. Bellingham", "full_name": "Jude Bellingham"})
    assert not matches_name(players, "Jude Saka").any()


def test_search_works_without_full_name_column(make_players):
    players = make_players({"player_name": "B. Saka"}).drop(columns="full_name")
    assert matches_name(players, "saka").all()


def test_name_search_looks_in_all_seasons_and_returns_newest(make_players):
    players = make_players(
        {"player_id": 7, "player_name": "B. Saka", "full_name": "Bukayo Saka", "season": 2024},
        {"player_id": 7, "player_name": "B. Saka", "full_name": "Bukayo Saka", "season": 2025},
    )
    # The chosen season (2023) has no row for him, but a name search still finds his newest season.
    result = filter_players(players, SearchFilters(season=2023, name="Bukayo"))
    assert list(result["season"]) == [2025]


# ---------- Filters ----------

def test_without_name_only_the_chosen_season_is_shown(make_players):
    players = make_players({"player_id": 1, "season": 2024}, {"player_id": 2, "season": 2025})
    result = filter_players(players, SearchFilters(season=2025))
    assert list(result["player_id"]) == [2]


def test_age_filter_keeps_players_with_unknown_age(make_players):
    # Unknown age (NULL) = missing or unrealistic birth date. These players are kept, not hidden.
    players = make_players(
        {"player_id": 1, "age": 20},
        {"player_id": 2, "age": 30},
        {"player_id": 3, "age": None},
    )
    result = filter_players(players, SearchFilters(season=2025, age_range=(18, 24)))
    assert sorted(result["player_id"]) == [1, 3]


def test_min_pass_accuracy_removes_players_without_accuracy(make_players):
    players = make_players(
        {"player_id": 1, "pass_accuracy_pct": 88.0},
        {"player_id": 2, "pass_accuracy_pct": 70.0},
        {"player_id": 3, "pass_accuracy_pct": None},
    )
    result = filter_players(players, SearchFilters(season=2025, min_pass_accuracy=85))
    assert list(result["player_id"]) == [1]


def test_minutes_and_appearances_filters(make_players):
    players = make_players(
        {"player_id": 1, "minutes_played": 1600, "appearances": 20},
        {"player_id": 2, "minutes_played": 400, "appearances": 20},
        {"player_id": 3, "minutes_played": 1600, "appearances": 5},
    )
    result = filter_players(players, SearchFilters(season=2025, min_minutes=1500, min_appearances=10))
    assert list(result["player_id"]) == [1]


def test_results_sorted_by_rating_with_unrated_last(make_players):
    players = make_players(
        {"player_id": 1, "rating": 6.8},
        {"player_id": 2, "rating": None},
        {"player_id": 3, "rating": 7.4},
    )
    result = filter_players(players, SearchFilters(season=2025))
    assert list(result["player_id"]) == [3, 1, 2]
