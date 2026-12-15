CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.mart_league_season
-- League summary per season 
 AS
SELECT
  m.league_id,
  l.league_name,
  l.country_name,
  l.region,
  l.logo_url,
  m.season,
  s.season_label,
  COUNT(*) AS matches_played,
  SUM(home_goals + away_goals) AS total_goals,
  ROUND(AVG(home_goals + away_goals), 2) AS avg_goals_per_match,
  ROUND(AVG(CASE WHEN result = 'HOME_WIN' THEN 1 ELSE 0 END) * 100, 1) AS home_win_pct,
  ROUND(AVG(CASE WHEN result = 'DRAW' THEN 1 ELSE 0 END) * 100, 1) AS draw_pct,
  ROUND(AVG(CASE WHEN result = 'AWAY_WIN' THEN 1 ELSE 0 END) * 100, 1) AS away_win_pct
FROM
  football_scouting.gold.fct_match m
  LEFT JOIN football_scouting.gold.dim_league l ON m.league_id = l.league_id
  LEFT JOIN football_scouting.gold.dim_season s ON m.league_id = s.league_id AND m.season = s.season
WHERE
  m.is_finished
GROUP BY ALL;
