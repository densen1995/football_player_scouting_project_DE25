# ⚽ ScoutHub - Football Scouting & Player Analytics Platform

A data engineering MVP that collects professional football data from **API-Football**,
processes it in **Databricks** with a **Medallion Architecture** (bronze → silver → gold) in a
Lakeflow Declarative Pipeline, and shows it in a **Streamlit** scouting dashboard (a **Databricks App**).

The platform is a **decision-support tool**: it shows transparent statistics and historical trends.
It does not decide which player a club should sign.

👉 **Setup and scheduling in Databricks: [docs/DATABRICKS_SETUP_GIT_WORKFLOW.md]**

---

## Architecture

```
 API-Football (REST, API key in a Databricks secret)
        │  ingestion/ingest_api_football  ( Job task 1)
        │    historical: leagues, teams, players + season stats, matches   (daily: finished seasons once,
        │                                                                   current season refreshed)
        │    live:       live scores                                       (every 15-30 min)
        ▼
 Volume  football_scouting.default.raw/<leagues|teams|players|fixtures>/*.json
        │
        │  ┌──────────── Lakeflow Declarative Pipeline "football_scouting" (Job task 2) ────────────┐
        ▼  │                                                                                      │
 BRONZE    │ STREAMING TABLES     raw_leagues, raw_teams, raw_players, raw_fixtures  (new files only)
        ▼  │
 SILVER    │ STREAMING TABLES     leagues, seasons, teams, player_season_stats, fixtures
           │                      (parsed JSON + data quality expectations)
        ▼  │
 GOLD      │ MATERIALIZED VIEWS   dim_league, dim_season, dim_team, dim_player,
           │                      fct_player_season, fct_match,
           │                      mart_player_scouting, mart_team_season, mart_league_season
           └──────────────────────────────────────────────────────────────────────────────────────┘
        │  databricks-sql-connector → SQL Warehouse (app service principal)
        ▼
 STREAMLIT (Databricks App)  search with photos, player profile + trends, compare, leagues, teams
```

## Leagues

20 leagues across the target regions of the plan, loaded in this order of priority.


| Region | Leagues |
|---|---|
| Europe - top 5 | Premier League, La Liga, Serie A, Bundesliga, Ligue 1 |
| Europe - other | Eredivisie, Primeira Liga, Jupiler Pro League, Championship, Süper Lig, Scottish Premiership, Austrian Bundesliga, Swiss Super League, Danish Superliga, Allsvenskan, Eliteserien |
| South America | Brasileirão Serie A, Liga Profesional Argentina |
| North America | MLS, Liga MX |

Seasons: from `FIRST_SEASON` (default 2022) up to the **current season**. The notebook reads the
available seasons from the API, so new seasons are added automatically. That's roughly 10,000 player-season
rows per season: plenty for scouting, and still fast for the pipeline and the dashboard.

## Gold data model (star schema)


![Gold data model](football_scouting/docs/data_model.png)


```
         dim_league ──── dim_season
              │              │
 dim_team ── fct_player_season ── dim_player        grain: player + team + league + season
    │
 fct_match                                          grain: one match
```

| Table | Type | Grain / content |
|---|---|---|
| `dim_league` | dimension | league, country, region, logo |
| `dim_season` | dimension | league + season, dates, label (`2023/24`) |
| `dim_team` | dimension | team, logo, venue |
| `dim_player` | dimension | player, age, nationality, position, **photo url** |
| `fct_player_season` | fact | additive counts only: minutes, goals, assists, passes, accurate passes, tackles, dribbles, rating |
| `fct_match` | fact | date, teams, score, status, result |
| `mart_player_scouting` | mart | wide table for the dashboard: ratios (pass accuracy %, per-90) + **development vs previous season** |
| `mart_team_season` | mart | league table (W/D/L, goals, points) |
| `mart_league_season` | mart | goals per match, home/draw/away % |

## Data quality

- **Bronze:** expectation `raw_json IS NOT NULL`
- **Silver:** expectations per table, e.g. `player_id` / `player_name` not NULL, no negative stats,
  minutes ≤ 6000, rating 0-10, valid match date, home team ≠ away team. Results are in the pipeline UI
- **Gold:** duplicates removed (`MAX_BY` / `QUALIFY ROW_NUMBER()` keeps the newest download);
  player stats under a team that isn't in that league's team list are dropped if they have 0 minutes,
  and kept with an inferred team (`dim_team.is_inferred`) if they have minutes,
  plus checks in `explorations/eda_gold` (duplicates, unrealistic ages, missing dimensions),
- **Unit Test** Pytest for statistics and player filters

## Project structure

```
football_scouting/                     the pipeline project
  setup_unity_catalog.ipynb            catalog, schemas, volume (run once)
  ingestion/ingest_api_football.py     API → JSON files (Job task, not part of the pipeline)
  transformations/
    bronze/raw_*.sql                   streaming tables
    silver/*.py                        streaming tables + expectations
    gold/dim_*.sql, fct_*.sql, mart_*.sql   materialized views
  utilities/utils.py                   JSON schemas + helper functions
  explorations/                        EDA notebooks (not run by the pipeline)
dashboard/                             Streamlit app (Databricks App) - structure below
docs/data_model.dbml                   gold data model - paste into dbdiagram.io
docs/DATABRICKS_SETUP_GIT_WORKFLOW.md               step-by-step setup + scheduling
docs/football_scouting(2).png
.github/workflows/ci.yml               GitHub Actions: lint + checks on every push
tests/
conftest.py, test_filters.py           unit testing(pytest)
test_stats.py
```

### Dashboard structure

```
dashboard/
├── app.py                 entry point: page config, logo, navigation (Databricks App runs this)
├── app.yaml               Databricks App config
├── requirements.txt
├── constants.py           settings, image paths, page list, table columns
├── assets/                football_scouting.png (Home page picture), logo_wide.svg, logo_icon.svg
├── utils/                 data.py (Databricks), formatting.py, filters.py, stats.py
├── components/            player_card, player_header, season_metrics, photo_row, search_filters
└── app_pages/             home, player_search, player_profile, compare_players, league_analysis, team_analysis
```

## Secrets

- API-Football key: Databricks secret scope `football`, key `api_football_key`
- Dashboard: no secret needed - the Databricks App uses its own service principal

## Limitations

- Recent seasons need a paid API plan (e.g. Pro, 7,500 calls/day). The free plan has ~100 calls/day
  and only some older seasons. The ingestion is resumable, so it continues on the next run when the budget is used up
- "Live" means polling every 15-30 minutes, not millisecond streaming
- Season `passes.accuracy` from API-Football is a pass completion percentage; it is turned into a count of accurate passes
 (passes x % / 100, see `fct_player_season.sql`) so it can be summed over teams and seasons. Seasons 2022-2024 have no accuracy value from the API, so their pass accuracy is unknown
- Statistics don't capture personality, tactics, injuries etc.

## Future work

- Kafka between the API polling and Databricks
- Per-match player statistics (`fct_player_match`) and match events
- More leagues and seasons (Asia, Africa)
- Injuries, tactics, personality, and market value

Developer: Dennis (Data Engineer)
 
