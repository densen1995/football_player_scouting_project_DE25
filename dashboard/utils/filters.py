"""Player search: the chosen filters and the logic that applies them ."""

from dataclasses import dataclass, field

from constants import AGE_MAX, AGE_MIN
from utils.formatting import simplify


@dataclass
class SearchFilters:
    season: int
    name: str = ""
    regions: list = field(default_factory=list)
    leagues: list = field(default_factory=list)
    positions: list = field(default_factory=list)
    age_range: tuple = (AGE_MIN, AGE_MAX)
    only_improving: bool = False
    min_minutes: int = 0
    min_appearances: int = 0
    min_pass_accuracy: int = 0


def matches_name(players, search):
    """True for players whose short name ('J. Bellingham') or full name ('Jude ... Bellingham') contains
    every typed word. 'jude bellingham', 'Bellingham', 'J. Bell' and 'mbappe' (without accent) all work."""
    # full_name only exists after the pipeline has run with the new mart - until then, search the short name only
    full_name = players["full_name"].fillna("") if "full_name" in players.columns else ""
    names = (players["player_name"].fillna("") + " " + full_name).map(simplify)
    match = names == names  # all True
    for word in simplify(search).split():
        match &= names.str.contains(word, regex=False)
    return match


def filter_players(players, filters):
    """Applies the filters one by one. Best rated players with the most minutes come first.

    Searching by name looks through ALL seasons (you are looking for a player, not a season), so a
    player is also found when his newest season isn't loaded yet. Without a name, one season is shown.
    """
    if filters.name:
        result = players[matches_name(players, filters.name)]
    else:
        result = players[players["season"] == filters.season]
    if filters.regions:
        result = result[result["region"].isin(filters.regions)]
    if filters.leagues:
        result = result[result["league_name"].isin(filters.leagues)]
    if filters.positions:
        result = result[result["position"].isin(filters.positions)]
    # players with an unknown age are kept
    result = result[result["age"].between(*filters.age_range) | result["age"].isna()]
    result = result[result["minutes_played"] >= filters.min_minutes]
    result = result[result["appearances"] >= filters.min_appearances]
    if filters.min_pass_accuracy > 0:
        result = result[result["pass_accuracy_pct"] >= filters.min_pass_accuracy]
    if filters.only_improving:
        result = result[result["development_trend"] == "Improving"]
    if filters.name:
        # one row per player: his newest season (and the club where he played most in that season)
        result = result.sort_values(["season", "minutes_played"], ascending=False).drop_duplicates("player_id")
    return result.sort_values(["rating", "minutes_played"], ascending=False, na_position="last")
