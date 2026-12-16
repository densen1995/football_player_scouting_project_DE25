"""League analysis: league summary per season and top scorers per league."""

import streamlit as st

from components.photo_row import photo_row
from constants import LEAGUE_SUMMARY_COLUMNS, TOP_SCORERS_PER_LEAGUE
from utils.data import load_gold_data
from utils.formatting import season_formatter, show

st.title("League analysis")

players, _, leagues = load_gold_data()
if leagues.empty:
    st.warning("No finished matches in gold.mart_league_season yet.")
    st.stop()

season = st.selectbox(
    "Season",
    sorted(leagues["season"].unique(), reverse=True),
    format_func=season_formatter(leagues),
)
season_leagues = leagues[leagues["season"] == season].sort_values("avg_goals_per_match", ascending=False)

st.dataframe(
    season_leagues[LEAGUE_SUMMARY_COLUMNS],
    column_config={"logo_url": st.column_config.ImageColumn("Logo")},
    hide_index=True,
)

st.subheader("Average goals per match")
st.bar_chart(season_leagues, x="league_name", y="avg_goals_per_match", horizontal=True)

st.subheader("Top scorers per league")
for league_name in sorted(season_leagues["league_name"].dropna().unique()):
    top = (
        players[(players["league_name"] == league_name) & (players["season"] == season)]
        .sort_values("goals", ascending=False)
        .head(TOP_SCORERS_PER_LEAGUE)
    )
    st.markdown(f"**{league_name}**")
    photo_row(
        top.to_dict("records"),
        width=80,
        caption=lambda player: f"{player['player_name']} - {show(player['goals'])} goals",
        slots=TOP_SCORERS_PER_LEAGUE,
    )
