"""Home page: banner picture, title, key numbers and links to the other pages."""

import streamlit as st

from constants import APP_TITLE, IMAGE_ALT, IMAGE_PATH, PAGE_HOME, PAGES
from utils.data import load_gold_data

# Full-width banner picture across the whole page, title below it
st.image(str(IMAGE_PATH), width="stretch", alt=IMAGE_ALT)

st.title(APP_TITLE)
st.markdown(
    "Find, profile and compare professional football players across **20-21 leagues** in Europe "
    "and the Americas - with photos, season statistics and development over time."
    "More than just a **Hub** "
)
st.caption("A decision-support tool: the transparent statistics support scouting, they don't replace it.")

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
