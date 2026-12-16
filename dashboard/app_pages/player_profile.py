"""Player profile: photo, info, latest season, totals over all seasons and development over the seasons."""

import streamlit as st

from components.career_totals import career_totals
from components.player_header import player_header
from components.season_metrics import season_metrics
from constants import PROFILE_HISTORY_COLUMNS, SELECTED_PLAYER_KEY
from utils.data import load_gold_data
from utils.formatting import player_labels, show
from utils.stats import calculate_career_totals, season_trend

st.title("Player profile")

players, _, _ = load_gold_data()
labels = player_labels(players)
player_ids = sorted(labels, key=labels.get)

# The player chosen with "View profile" on the search page, otherwise the first one
default_id = st.session_state.get(SELECTED_PLAYER_KEY, player_ids[0])
player_id = st.selectbox(
    "Choose a player (type to search)",
    player_ids,
    index=player_ids.index(default_id) if default_id in player_ids else 0,
    format_func=lambda pid: labels.get(pid, str(pid)),
)
st.session_state[SELECTED_PLAYER_KEY] = player_id

history = players[players["player_id"] == player_id].sort_values(["season", "minutes_played"])
latest = history.iloc[-1]

player_header(latest)

st.subheader(f"Season {show(latest['season_label'])}")
season_metrics(latest)

career_totals(calculate_career_totals(history))

st.subheader("Performance trends")
trend = season_trend(history)
if len(trend) < 2:
    st.info("Only one season of data for this player - trends need at least two seasons.")
else:
    chart1, chart2 = st.columns(2)
    with chart1:
        st.caption("Goals and assists per 90 minutes")
        st.line_chart(trend, x="season", y=["goals_per_90", "assists_per_90"])
    with chart2:
        st.caption("Minutes played per season")
        st.bar_chart(trend, x="season", y="minutes_played")

st.subheader("Season by season")
st.dataframe(history[PROFILE_HISTORY_COLUMNS], hide_index=True)
