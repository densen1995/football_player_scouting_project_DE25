"""
Entry point that runs as a Databricks App.
"""

import streamlit as st

from constants import APP_ICON, APP_TITLE, LOGO_ICON_PATH, LOGO_WIDE_PATH, PAGES

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

# Logo: wide version in the sidebar, small icon in the corner when the sidebar is closed
st.logo(LOGO_WIDE_PATH.read_text(encoding="utf-8"), icon_image=LOGO_ICON_PATH.read_text(encoding="utf-8"), size="large")

page = st.navigation(
    [st.Page(p.path, title=p.title, icon=p.icon, default=p.default) for p in PAGES],
    position="sidebar",
)

st.sidebar.caption("Data: API-Football → Databricks (bronze → silver → gold)")
st.sidebar.caption("Statistics support scouting - they do not replace it.")

page.run()
