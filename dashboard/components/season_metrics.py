"""Row of key numbers for one player season."""

import pandas as pd
import streamlit as st

from utils.formatting import percent, show


def season_metrics(player):
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Appearances", show(player["appearances"]))
    m2.metric("Minutes", show(player["minutes_played"]))
    m3.metric("Goals", show(player["goals"]))
    m4.metric("Assists", show(player["assists"]))
    m5.metric("Pass accuracy", percent(player["pass_accuracy_pct"]))
    m6.metric(
        "Rating",
        "-" if pd.isna(player["rating"]) else f"{player['rating']:.2f}",
        None if pd.isna(player["rating_change"]) else f"{player['rating_change']:+.2f} vs last season",
    )
