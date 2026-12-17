"""Small helpers that turn values into nice text for the screen."""

import unicodedata
import pandas as pd

from constants import NO_PHOTO


def photo(url):
    """Return the photo url, or a placeholder if the player has no photo."""
    return url if isinstance(url, str) and url.startswith("http") else NO_PHOTO


def show(value):
    """Nice text for a value: '-' when it is empty, 23 instead of 23.0."""
    if value is None or pd.isna(value):
        return "-"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def percent(value):
    """84.123 -> '84.1%', empty -> '-'."""
    return "-" if value is None or pd.isna(value) else f"{value:.1f}%"


def player_labels(players):
    """{player_id: 'J. Bellingham (Real Madrid) - Jude Victor William Bellingham'} from each player's newest season.

    The full name is added so you can type a first name like 'Jude' in the player dropdowns.
    """
    newest = players.sort_values("season").drop_duplicates("player_id", keep="last")
    labels = {}
    for row in newest.to_dict("records"):
        label = f"{row['player_name']} ({row['team_name']})"
        full_name = row.get("full_name")
        if isinstance(full_name, str) and full_name and full_name != row["player_name"]:
            label += f" - {full_name}"
        labels[row["player_id"]] = label
    return labels


def simplify(text):
    """Text for searching: lower case, without accents. 'Mbappé' -> 'mbappe'."""
    if not isinstance(text, str):
        return ""
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return without_accents.lower()


def season_formatter(df):
    """Return a function for selectbox format_func: season (2023) -> label from the data.

    The label comes from the gold column season_label: '2023/24' for European leagues, '2023' for
    calendar-year leagues like MLS. If the table has both kinds for one season, both are shown.
    """
    labels = {}
    if "season_label" in df.columns:
        for season, group in df.dropna(subset=["season"]).groupby("season"):
            unique_labels = sorted(group["season_label"].dropna().unique(), reverse=True)
            if unique_labels:
                labels[int(season)] = " · ".join(unique_labels)

    def format_season(season):
        return labels.get(int(season), str(season))

    return format_season

def number(value):
    """11850 -> '11,850', empty -> '-'."""
    return "-" if value is None or pd.isna(value) else f"{value:,.0f}"


def plural(count, word):
    """plural(1, 'season') -> '1 season', plural(4, 'season') -> '4 seasons'."""
    return f"{count} {word}" if count == 1 else f"{count} {word}s"
