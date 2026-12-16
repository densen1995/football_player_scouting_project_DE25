"""Compare up to 4 players of one season side by side."""

import streamlit as st

from components.photo_row import photo_row
from constants import COMPARE_COLUMNS, PER_90_COLUMNS
from utils.data import load_gold_data
from utils.formatting import player_labels, season_formatter, show

st.title("Compare players")

players, _, _ = load_gold_data()
labels = player_labels(players)

season = st.selectbox(
    "Season",
    sorted(players["season"].dropna().unique(), reverse=True),
    format_func=season_formatter(players),
)
season_players = players[players["season"] == season]
chosen_ids = st.multiselect(
    "Choose up to 4 players",
    sorted(season_players["player_id"].unique(), key=lambda pid: labels.get(pid, str(pid))),
    max_selections=4,
    format_func=lambda pid: labels.get(pid, str(pid)),
)

if not chosen_ids:
    st.info("Choose players above to compare them.")
    st.stop()

chosen = (
    season_players[season_players["player_id"].isin(chosen_ids)]
    .sort_values("minutes_played", ascending=False)
    .drop_duplicates("player_id")  # one row per player (their main team)
)

photo_row(
    chosen.to_dict("records"),
    width=130,
    title=lambda player: player["player_name"],
    caption=lambda player: f"{player['team_name']} · {player['position']}",
)

st.subheader("Per 90 minutes")
st.bar_chart(chosen.set_index("player_name")[PER_90_COLUMNS].T, stack=False)

st.subheader("All numbers")
# players become columns; every value is formatted as text because one column now mixes text and numbers
all_numbers = chosen[COMPARE_COLUMNS].set_index("player_name").T
st.dataframe(all_numbers.apply(lambda column: column.map(show)))
