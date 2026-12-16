"""Load the gold tables from Databricks.

The app runs as a Databricks App: Databricks logs it in with its own service principal and gives it
the SQL Warehouse id in the DATABRICKS_WAREHOUSE_ID environment variable.
"""

import os

import pandas as pd
import streamlit as st
from databricks import sql
from databricks.sdk.core import Config

from constants import CACHE_TTL_SECONDS, GOLD, LEAGUES_TABLE, PLAYERS_TABLE, TEAMS_TABLE


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Loading data from Databricks...")
def load_table(table_name):
    """Read one gold table into a pandas DataFrame. Cached, so every page can call it cheaply."""
    warehouse_id = os.getenv("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id:
        raise RuntimeError("DATABRICKS_WAREHOUSE_ID is not set. Add the SQL Warehouse resource to the app.")
    config = Config()  # inside Databricks Apps: host + service principal credentials come from the environment
    with sql.connect(
        server_hostname=config.host,
        http_path=f"/sql/1.0/warehouses/{warehouse_id}",
        credentials_provider=lambda: config.authenticate,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT * FROM {GOLD}.{table_name}")
            columns = [column[0] for column in cursor.description]
            return pd.DataFrame(cursor.fetchall(), columns=columns)


def load_gold_data():
    """Return (players, teams, leagues). Stops the page with a message if the data can't be loaded."""
    try:
        players = load_table(PLAYERS_TABLE)
        teams = load_table(TEAMS_TABLE)
        leagues = load_table(LEAGUES_TABLE)
    except Exception as error:
        st.error(
            "Could not load data from Databricks. Check that the app has the SQL Warehouse resource "
            "and that its service principal has SELECT on football_scouting.gold (docs/DATABRICKS_SETUP.md, step 10)."
        )
        st.exception(error)
        st.stop()

    if players.empty:
        st.warning(f"The table gold.{PLAYERS_TABLE} is empty. Run the ingestion notebook and the pipeline first.")
        st.stop()

    return players, teams, leagues
