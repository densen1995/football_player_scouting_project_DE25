"""Top of the Player profile page: big photo + basic information."""

import streamlit as st

from utils.formatting import photo, show


def player_header(player):
    photo_column, info_column = st.columns([1, 3])
    photo_column.image(photo(player["photo_url"]), width=200, alt=show(player["player_name"]))
    with info_column:
        st.header(player["player_name"])
        full_name = player.get("full_name")
        if isinstance(full_name, str) and full_name and full_name != player["player_name"]:
            st.caption(f"Full name: {full_name}")
        st.write(f"**Team:** {show(player['team_name'])}  |  **League:** {show(player['league_name'])}")
        st.write(f"**Position:** {show(player['position'])}  |  **Height:** {show(player['height_cm'])} cm")
        st.write(f"**Age:** {show(player['age'])}  |  **Nationality:** {show(player['nationality'])}")
        st.write(f"**Development:** {show(player['development_trend'])}")