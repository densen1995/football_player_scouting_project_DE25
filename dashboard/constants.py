"""Settings used across the dashboard."""

from pathlib import Path
from typing import NamedTuple

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
APP_TITLE = "Football Scouting and Player Analytics Platform"
APP_ICON = "⚽"  # browser tab icon

# ---------------------------------------------------------------------------
# Images (files in dashboard/assets/ )
# Paths are built from this file's location, so they work wherever the app is started.
# ---------------------------------------------------------------------------
ASSETS_DIR = Path(__file__).parent / "assets"
LOGO_WIDE_PATH = ASSETS_DIR / "logo_wide.svg"  # sidebar logo
LOGO_ICON_PATH = ASSETS_DIR / "logo_icon.svg"  # top-left logo when the sidebar is closed
IMAGE_PATH = ASSETS_DIR / "football_scouting.png"  # big picture on the Home page
IMAGE_ALT = "Football scouts analysing players on a big screen"

NO_PHOTO = "https://media.api-sports.io/football/players/0.png"  # placeholder player photo

# ---------------------------------------------------------------------------
# Data (Databricks gold layer)
# ---------------------------------------------------------------------------
GOLD = "football_scouting.gold"
PLAYERS_TABLE = "mart_player_scouting"
TEAMS_TABLE = "mart_team_season"
LEAGUES_TABLE = "mart_league_season"
CACHE_TTL_SECONDS = 600  # reload data from Databricks every 10 minutes

# ---------------------------------------------------------------------------
# Pages (the order here is the order in the navigation menu)
# ---------------------------------------------------------------------------


class AppPage(NamedTuple):
    path: str  # relative to app.py
    title: str
    icon: str
    description: str  # shown on the Home page
    default: bool = False


PAGE_HOME = "app_pages/home.py"
PAGE_PLAYER_SEARCH = "app_pages/player_search.py"
PAGE_PLAYER_PROFILE = "app_pages/player_profile.py"
PAGE_COMPARE_PLAYERS = "app_pages/compare_players.py"
PAGE_LEAGUE_ANALYSIS = "app_pages/league_analysis.py"
PAGE_TEAM_ANALYSIS = "app_pages/team_analysis.py"

PAGES = [
    AppPage(PAGE_HOME, "Home", ":material/home:", "Overview", default=True),
    AppPage(PAGE_PLAYER_SEARCH, "Player search", ":material/person_search:",
            "Find players with scouting filters: season, league, position, age, minutes, pass accuracy."),
    AppPage(PAGE_PLAYER_PROFILE, "Player profile", ":material/badge:",
            "Photo, season numbers and development over the seasons."),
    AppPage(PAGE_COMPARE_PLAYERS, "Compare players", ":material/compare_arrows:",
            "Up to 4 players side by side, per 90 minutes."),
    AppPage(PAGE_LEAGUE_ANALYSIS, "League analysis", ":material/emoji_events:",
            "Goals per match, home/draw/away % and top scorers per league."),
    AppPage(PAGE_TEAM_ANALYSIS, "Team analysis", ":material/shield:",
            "League table and each team's player contributions."),
]

# Session state key: the player shown on the Player profile page
SELECTED_PLAYER_KEY = "selected_player_id"

# ---------------------------------------------------------------------------
# Player search
# ---------------------------------------------------------------------------
AGE_MIN, AGE_MAX = 15, 45
CARDS_PER_ROW = 4
MAX_CARDS = 12

# ---------------------------------------------------------------------------
# Columns shown in the tables
# ---------------------------------------------------------------------------
SEARCH_RESULT_COLUMNS = [
    "photo_url", "player_name", "age", "position", "team_name", "league_name",
    "appearances", "minutes_played", "goals", "assists", "pass_accuracy_pct",
    "rating", "development_trend",
]
PROFILE_HISTORY_COLUMNS = [
    "season_label", "team_name", "league_name", "appearances", "minutes_played", "goals", "assists",
    "pass_accuracy_pct", "key_passes", "tackles", "successful_dribbles", "rating", "development_trend",
]
PER_90_COLUMNS = ["goals_per_90", "assists_per_90", "key_passes_per_90", "tackles_per_90", "dribbles_per_90"]
COMPARE_COLUMNS = [
    "player_name", "team_name", "league_name", "age", "appearances", "minutes_played", "goals",
    "assists", "pass_accuracy_pct", "tackles", "interceptions", "duels_won_pct",
    "successful_dribbles", "rating",
]
LEAGUE_SUMMARY_COLUMNS = [
    "logo_url", "league_name", "country_name", "region", "matches_played", "total_goals",
    "avg_goals_per_match", "home_win_pct", "draw_pct", "away_win_pct",
]
LEAGUE_TABLE_COLUMNS = [
    "logo_url", "team_name", "played", "wins", "draws", "losses",
    "goals_for", "goals_against", "goal_difference", "points",
]
SQUAD_COLUMNS = [
    "photo_url", "player_name", "position", "age", "appearances", "minutes_played",
    "goals", "assists", "rating",
]
TOP_SCORERS_PER_LEAGUE = 5
TOP_CONTRIBUTORS = 10
