"""Team analysis: league table and the players of one team."""

import streamlit as st

from constants import LEAGUE_TABLE_COLUMNS, SQUAD_COLUMNS, TOP_CONTRIBUTORS
from utils.data import load_gold_data
from utils.formatting import season_formatter

st.title("Team analysis")

players, teams, _ = load_gold_data()
if teams.empty:
    st.warning("No finished matches in gold.mart_team_season yet.")
    st.stop()

col1, col2 = st.columns(2)
league = col1.selectbox("League", sorted(teams["league_name"].dropna().unique()))
league_teams = teams[teams["league_name"] == league]
season = col2.selectbox(
    "Season",
    sorted(league_teams["season"].unique(), reverse=True),
    format_func=season_formatter(league_teams),
)

table = league_teams[league_teams["season"] == season].sort_values(
    ["points", "goal_difference", "goals_for"], ascending=False
)
st.subheader("League table")
st.dataframe(
    table[LEAGUE_TABLE_COLUMNS],
    column_config={"logo_url": st.column_config.ImageColumn("")},
    hide_index=True,
)

team_name = st.selectbox("Choose a team to see its players", table["team_name"].tolist())
squad = players[
    (players["team_name"] == team_name) & (players["season"] == season) & (players["league_name"] == league)
].copy()

st.subheader(f"Player contributions - {team_name}")
squad["goal_contributions"] = squad["goals"] + squad["assists"]
top_contributors = squad.sort_values("goal_contributions", ascending=False).head(TOP_CONTRIBUTORS)
st.bar_chart(top_contributors, x="player_name", y=["goals", "assists"], horizontal=True)

st.dataframe(
    squad.sort_values("minutes_played", ascending=False)[SQUAD_COLUMNS],
    column_config={"photo_url": st.column_config.ImageColumn("Photo")},
    hide_index=True,
)
