"""Home page: title + scouting picture, key numbers and links to the other pages."""

import streamlit as st

from constants import APP_TITLE, IMAGE_ALT, IMAGE_PATH, PAGE_HOME, PAGES
from utils.data import load_gold_data

text_column, image_column = st.columns([3, 2], gap="large", vertical_alignment="center")
with text_column:
    st.title(APP_TITLE)
    st.markdown(
        "Find, profile and compare professional football players across **20 leagues** in Europe "
        "and the Americas - with photos, season statistics and development over time." 
        "More than just a **Guide!!** "
    )
    st.caption("A decision-support tool: the transparent statistics support scouting with historic trends, " \
    "doesn't replace or decide")
with image_column:
    st.image(str(IMAGE_PATH), width="stretch", alt=IMAGE_ALT)

players, teams, leagues = load_gold_data()

with st.container(horizontal=True):
    st.metric("Players", f"{players['player_id'].nunique():,}", border=True)
    st.metric("Teams", f"{players['team_id'].nunique():,}", border=True)
    st.metric("Leagues", f"{players['league_id'].nunique():,}", border=True)
    st.metric("Seasons", f"{players['season'].nunique():,}", border=True)

st.subheader("Where do we navigate to ?")
other_pages = [page for page in PAGES if page.path != PAGE_HOME]
for start in range(0, len(other_pages), 3):
    for column, page in zip(st.columns(3), other_pages[start:start + 3]):
        with column.container(border=True, height="stretch"):
            st.page_link(page.path, label=page.title, icon=page.icon)
            st.caption(page.description)
