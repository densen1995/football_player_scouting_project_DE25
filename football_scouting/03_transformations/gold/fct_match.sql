-- one row per match. Live polling downloads the same match many times,
-- QUALIFY keeps only the newest version (= the latest score).
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.fct_match
COMMENT "Fact match - gold layer" AS
SELECT
  fixture_id AS match_id,
  league_id,
  season,
  round,
  CAST(match_datetime AS DATE) AS match_date,
  match_datetime,
  home_team_id,
  away_team_id,
  home_goals,
  away_goals,
  status,
  status IN ('FT', 'AET', 'PEN') AS is_finished,   -- full time / after extra time / after penalties
  CASE
    WHEN status NOT IN ('FT', 'AET', 'PEN') THEN NULL
    WHEN home_goals > away_goals THEN 'HOME_WIN'
    WHEN home_goals < away_goals THEN 'AWAY_WIN'
    ELSE 'DRAW'
  END AS result,
  venue_name,
  referee
FROM
  football_scouting.silver.fixtures
QUALIFY ROW_NUMBER() OVER (PARTITION BY fixture_id ORDER BY ingested_at DESC) = 1;
