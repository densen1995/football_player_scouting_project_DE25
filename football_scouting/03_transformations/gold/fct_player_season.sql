-- one row per player, team, league and season.
-- QUALIFY ROW_NUMBER() = 1 keeps only the newest download of each row (removes duplicates).
-- Measures are additive only: they can be summed over teams, leagues and seasons.
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.fct_player_season
COMMENT "Fact player season statistics - gold layer" AS
WITH latest AS (
  SELECT
    *
  FROM
    football_scouting.silver.player_season_stats
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY player_id, team_id, league_id, season
    ORDER BY ingested_at DESC
  ) = 1
),
league_teams AS (
  -- the teams the API lists for each league-season
  SELECT DISTINCT league_id, season, team_id
  FROM football_scouting.silver.teams
)
SELECT
  player_id,
  team_id,
  league_id,
  season,
  position,
  appearances,
  starts,
  minutes_played,
  goals,
  assists,
  shots,
  shots_on_target,
  passes,
  key_passes,
  tackles,
  interceptions,
  duels,
  duels_won,
  dribble_attempts,
  successful_dribbles,
  saves,
  goals_conceded,
  yellow_cards,
  red_cards,
  ROUND(rating, 2) AS rating,
  -- API-Football's season "passes.accuracy" is the pass completion PERCENTAGE). Accurate passes = passes x % / 100.
  -- Values outside 0-100 are treated as unknown (NULL), never shown as 100 %.
  CASE
    WHEN passes > 0 AND passes_accuracy_raw BETWEEN 0 AND 100
      THEN CAST(ROUND(passes * passes_accuracy_raw / 100) AS INT)
  END AS accurate_passes
  -- Only additive numbers (counts, minutes) are stored here. Ratios like pass accuracy %
  -- and per-90 stats can't be summed, so they are calculated in mart_player_scouting.
FROM
  latest
-- Data quality: API-Football sometimes puts a player's stats under a team that is not in that league
-- (e.g. "Liverpool U21" in the Premier League, "Iraq U20" in MLS). Those rows almost always have
-- 0 minutes, so they are dropped. Rows WITH minutes are kept (real stats, wrong team id in the API);
-- their team is added to dim_team as an inferred team (is_inferred = true).
WHERE
  league_id IN (SELECT league_id FROM football_scouting.silver.leagues)   -- only the leagues ingested
  AND (
    minutes_played > 0
    OR EXISTS (
      SELECT 1 FROM league_teams lt
      WHERE lt.league_id = latest.league_id AND lt.season = latest.season AND lt.team_id = latest.team_id
    )
  );

