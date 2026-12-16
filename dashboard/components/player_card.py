"""Player card with photo, key numbers and a 'View profile' button."""

import streamlit as st

from constants import PAGE_PLAYER_PROFILE, SELECTED_PLAYER_KEY
from utils.formatting import photo, show


def open_profile(player_id):
    """Remember the player and switch to the Player profile page."""
    st.session_state[SELECTED_PLAYER_KEY] = player_id
    st.switch_page(PAGE_PLAYER_PROFILE)


def player_card(player):
    """Show one player (a row of mart_player_scouting as a dict) in a bordered card."""
    with st.container(border=True):
        st.image(photo(player["photo_url"]), width=120, alt=show(player["player_name"]))
        st.markdown(f"**{player['player_name']}**")
        st.caption(f"{show(player['position'])} · {show(player['team_name'])} · Age {show(player['age'])}")
        st.caption(show(player["league_name"]))
        st.write(
            f"⚽ {show(player['goals'])} goals · 🅰️ {show(player['assists'])} assists · "
            f"⏱️ {show(player['minutes_played'])} min"
        )
        if st.button(
            "View profile",
            key=f"profile_{player['player_id']}_{player['team_id']}",
            icon=":material/badge:",
        ):
            open_profile(player["player_id"])
