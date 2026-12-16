"""Player search: name search + scouting filters, player cards with photos and a results table."""

import streamlit as st

from components.player_card import player_card
from components.search_filters import search_filters
from constants import CARDS_PER_ROW, MAX_CARDS, SEARCH_RESULT_COLUMNS
from utils.data import load_gold_data
from utils.filters import filter_players

st.title("Player search")

players, _, _ = load_gold_data()
filters = search_filters(players)
result = filter_players(players, filters)

st.subheader(f"{len(result)} players found")

# Player cards with photos (best results first)
top_players = result.head(MAX_CARDS).to_dict("records")
for start in range(0, len(top_players), CARDS_PER_ROW):
    for column, player in zip(st.columns(CARDS_PER_ROW), top_players[start:start + CARDS_PER_ROW]):
        with column:
            player_card(player)

# All results as a table (photos are shown inside the table too)
st.subheader("All results")
st.dataframe(
    result[SEARCH_RESULT_COLUMNS],
    column_config={
        "photo_url": st.column_config.ImageColumn("Photo"),
        "player_name": "Player",
        "pass_accuracy_pct": st.column_config.NumberColumn("Pass acc. %", format="%.1f"),
    },
    hide_index=True,
)
