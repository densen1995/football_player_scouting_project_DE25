"""Calculations on top of the gold data."""


def season_trend(history):
    """One row per season for a player: minutes, goals and assists summed, then per 90.

    The counts are summed first and per 90 is calculated afterwards. Averaging per-90 values would be
    wrong for a player with two clubs in one season: 0.50 and 0.00 is not 0.25 if he played 900 minutes
    at one club and 90 at the other.
    """
    trend = history.groupby("season", as_index=False).agg(
        minutes_played=("minutes_played", "sum"),
        goals=("goals", "sum"),
        assists=("assists", "sum"),
    )
    minutes = trend["minutes_played"].where(trend["minutes_played"] > 0)
    trend["goals_per_90"] = (trend["goals"] / minutes * 90).round(2)
    trend["assists_per_90"] = (trend["assists"] / minutes * 90).round(2)
    trend["season"] = trend["season"].astype(str)
    return trend


def calculate_career_totals(history):
    """Totals for one player over all loaded seasons (history = his rows of mart_player_scouting).

    Counts are summed. Ratios are calculated from the summed counts (not averaged), and the
    rating is weighted by minutes - the same rules as in the gold layer.
    """
    minutes = history["minutes_played"].sum()

    def per_90(column):
        return round(history[column].sum() / minutes * 90, 2) if minutes > 0 else None

    # pass accuracy: only seasons where accurate passes are known
    with_accuracy = history.dropna(subset=["accurate_passes"])
    passes_with_accuracy = with_accuracy["passes"].sum()
    pass_accuracy = (
        min(100, round(with_accuracy["accurate_passes"].sum() / passes_with_accuracy * 100, 1))
        if passes_with_accuracy > 0 else None
    )

    # rating: weighted by minutes, only rows that have a rating
    rated = history.dropna(subset=["rating"])
    rated_minutes = rated["minutes_played"].sum()
    rating = round((rated["rating"] * rated["minutes_played"]).sum() / rated_minutes, 2) if rated_minutes > 0 else None

    seasons = history.sort_values("season")
    return {
        "first_season": seasons["season_label"].iloc[0],
        "last_season": seasons["season_label"].iloc[-1],
        "seasons": history["season"].nunique(),
        "clubs": history["team_id"].nunique(),
        "appearances": history["appearances"].sum(),
        "minutes": minutes,
        "goals": history["goals"].sum(),
        "assists": history["assists"].sum(),
        "passes": history["passes"].sum(),
        "pass_accuracy_pct": pass_accuracy,
        "rating": rating,
        "goals_per_90": per_90("goals"),
        "assists_per_90": per_90("assists"),
        "key_passes_per_90": per_90("key_passes"),
        "tackles_per_90": per_90("tackles"),
        "dribbles_per_90": per_90("successful_dribbles"),
    }
