"""Name search + 'Scouting filters' box of the Player search page."""

import streamlit as st

from constants import AGE_MAX, AGE_MIN
from utils.filters import SearchFilters
from utils.formatting import season_formatter


def search_filters(players):
    """Show the filter widgets and return the chosen values as SearchFilters."""
    name = st.text_input("Search player by name", placeholder="e.g. Jude, Bellingham or J. Bellingham")

    with st.expander("Scouting filters", expanded=True):
        col1, col2, col3 = st.columns(3)
        season = col1.selectbox(
            "Season",
            sorted(players["season"].dropna().unique(), reverse=True),
            format_func=season_formatter(players),
        )
        regions = col1.multiselect("Region", sorted(players["region"].dropna().unique()))
        leagues = col1.multiselect("League", sorted(players["league_name"].dropna().unique()))
        positions = col2.multiselect("Position", sorted(players["position"].dropna().unique()))
        age_range = col2.slider("Age", AGE_MIN, AGE_MAX, (AGE_MIN, AGE_MAX))
        only_improving = col2.checkbox("Only players who are improving")
        min_minutes = col3.number_input("Minimum minutes played", 0, 5000, 0, step=100)
        min_appearances = col3.number_input("Minimum appearances", 0, 60, 0)
        min_pass_accuracy = col3.slider("Minimum pass accuracy %", 0, 100, 0)

    return SearchFilters(
        season=season,
        name=name,
        regions=regions,
        leagues=leagues,
        positions=positions,
        age_range=age_range,
        only_improving=only_improving,
        min_minutes=min_minutes,
        min_appearances=min_appearances,
        min_pass_accuracy=min_pass_accuracy,
    )
