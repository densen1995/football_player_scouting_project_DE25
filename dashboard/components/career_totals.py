"""'All seasons' section of the Player profile page: totals over all loaded seasons."""

import streamlit as st

from utils.formatting import number, percent, plural, show


def career_totals(totals):
    """totals: the dict from utils.stats.calculate_career_totals()."""
    st.subheader("All seasons")
    st.caption(
        f"{totals['first_season']} – {totals['last_season']} · {plural(totals['seasons'], 'season')} · "
        f"{plural(totals['clubs'], 'club')} (only the seasons loaded in the platform)"
    )

    with st.container(horizontal=True):
        st.metric("Appearances", number(totals["appearances"]), border=True)
        st.metric("Minutes", number(totals["minutes"]), border=True)
        st.metric("Goals", number(totals["goals"]), border=True)
        st.metric("Assists", number(totals["assists"]), border=True)
        st.metric("Passes", number(totals["passes"]), border=True)
        st.metric("Pass accuracy", percent(totals["pass_accuracy_pct"]), border=True)
        st.metric("Rating", show(totals["rating"]), border=True)

    st.caption(
        f"**Per 90 minutes:** goals {show(totals['goals_per_90'])} · assists {show(totals['assists_per_90'])} · "
        f"key passes {show(totals['key_passes_per_90'])} · tackles {show(totals['tackles_per_90'])} · "
        f"dribbles {show(totals['dribbles_per_90'])}"
    )
