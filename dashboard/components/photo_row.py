"""A row of player photos with a name and a caption under each photo."""

import streamlit as st

from utils.formatting import photo, show


def photo_row(players, width, caption, title=None, slots=None):
    """
    players: list of dicts (rows of mart_player_scouting)
    width:   photo width in pixels
    caption: function(player) -> text under the photo
    title:   optional function(player) -> bold text above the caption
    slots:   number of columns (default: one per player)
    """
    columns = st.columns(slots or max(len(players), 1))
    for column, player in zip(columns, players):
        column.image(photo(player["photo_url"]), width=width, alt=show(player["player_name"]))
        if title:
            column.markdown(f"**{title(player)}**")
        column.caption(caption(player))
