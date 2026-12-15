-- one row per player, team, league and season.
-- QUALIFY ROW_NUMBER() = 1 keeps only the newest download of each row (removes duplicates).
-- Measures are additive only: they can be summed over teams, leagues and seasons.
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.fct_player_season

-- Fact player season statistics 

 AS
WITH latest AS (
  SELECT
    *
  FROM
    football_scouting.silver.player_season_stats
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY player_id, team_id, league_id, season
    ORDER BY ingested_at DESC
  ) = 1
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
  
  -- API-Football's season "passes.accuracy" is the AVERAGE number of accurate passes per match,
  -- so: accurate passes = average x appearances. 

  CASE
    WHEN passes > 0 AND passes_accuracy_raw IS NOT NULL
      THEN LEAST(passes, CAST(ROUND(passes_accuracy_raw * appearances) AS INT))
  END AS accurate_passes
  -- Only additive numbers (counts, minutes) are stored here. Ratios like pass accuracy %
  -- and per-90 stats can't be summed, so they are calculated in mart_player_scouting.
FROM
  latest;
