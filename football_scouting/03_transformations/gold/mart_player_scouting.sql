-- table for the scouting dashboard: the fact joined with all dimensions,
-- plus "development": each season compared with the player's previous season.
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.mart_player_scouting
-- Player scouting mart (one row per player, team, league and season)  
AS
WITH season_totals AS (
  -- one row per player per season (adds up the numbers if the player changed club)
  SELECT
    player_id,
    season,
    -- rating weighted by minutes: 900 minutes at one club count 10x more than 90 at another.
    -- Rows without a rating are left out of both the top and the bottom of the division.
    SUM(rating * minutes_played)
      / NULLIF(SUM(CASE WHEN rating IS NOT NULL THEN minutes_played END), 0) AS rating,
    (SUM(goals) + SUM(assists)) / NULLIF(SUM(minutes_played), 0) * 90 AS contributions_per_90
  FROM
    football_scouting.gold.fct_player_season
  WHERE
    minutes_played > 0
  GROUP BY
    player_id, season
),
development AS (
  SELECT
    player_id,
    season,
    rating - LAG(rating) OVER (PARTITION BY player_id ORDER BY season) AS rating_change,
    contributions_per_90 - LAG(contributions_per_90) OVER (PARTITION BY player_id ORDER BY season) AS contributions_per_90_change
  FROM
    season_totals
)
SELECT
  -- player
  f.player_id,
  p.player_name,
  NULLIF(CONCAT_WS(' ', p.first_name, p.last_name), '') AS full_name,
  p.photo_url,
  p.age,
  p.birth_date,
  p.nationality,
  f.position,
  p.height_cm,
  -- team, league, season
  f.team_id,
  t.team_name,
  t.logo_url AS team_logo_url,
  f.league_id,
  l.league_name,
  l.country_name AS league_country,
  l.region,
  f.season,
  s.season_label,
  -- statistics
  f.appearances,
  f.starts,
  f.minutes_played,
  f.goals,
  f.assists,
  f.shots,
  f.shots_on_target,
  f.passes,
  f.key_passes,
  f.accurate_passes,
  f.tackles,
  f.interceptions,
  f.duels,
  f.duels_won,
  f.successful_dribbles,
  f.saves,
  f.yellow_cards,
  f.red_cards,
  f.rating,
  -- ratios, calculated from the additive numbers in the fact
  LEAST(100, ROUND(f.accurate_passes / NULLIF(f.passes, 0) * 100, 1)) AS pass_accuracy_pct,
  ROUND(f.duels_won / NULLIF(f.duels, 0) * 100, 1) AS duels_won_pct,
  -- "per 90 minutes" makes players with different playing time comparable
  ROUND(f.goals / NULLIF(f.minutes_played, 0) * 90, 2) AS goals_per_90,
  ROUND(f.assists / NULLIF(f.minutes_played, 0) * 90, 2) AS assists_per_90,
  ROUND(f.key_passes / NULLIF(f.minutes_played, 0) * 90, 2) AS key_passes_per_90,
  ROUND(f.tackles / NULLIF(f.minutes_played, 0) * 90, 2) AS tackles_per_90,
  ROUND(f.successful_dribbles / NULLIF(f.minutes_played, 0) * 90, 2) AS dribbles_per_90,
  -- compare development vs previous season
  ROUND(d.rating_change, 2) AS rating_change,
  ROUND(d.contributions_per_90_change, 2) AS contributions_per_90_change,
  CASE
    WHEN COALESCE(d.rating_change, d.contributions_per_90_change) IS NULL THEN 'No previous season'
    WHEN COALESCE(d.rating_change, d.contributions_per_90_change) > 0 THEN 'Improving'
    WHEN COALESCE(d.rating_change, d.contributions_per_90_change) < 0 THEN 'Declining'
    ELSE 'Stable'
  END AS development_trend
FROM
  football_scouting.gold.fct_player_season f
  JOIN football_scouting.gold.dim_player p ON f.player_id = p.player_id
  LEFT JOIN football_scouting.gold.dim_team t ON f.team_id = t.team_id
  LEFT JOIN football_scouting.gold.dim_league l ON f.league_id = l.league_id
  LEFT JOIN football_scouting.gold.dim_season s ON f.league_id = s.league_id AND f.season = s.season
  LEFT JOIN development d ON f.player_id = d.player_id AND f.season = d.season;
