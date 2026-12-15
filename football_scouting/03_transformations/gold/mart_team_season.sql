-- League table per season. Every finished match is counted twice:
-- once for the home team and once for the away team.
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.mart_team_season
COMMENT "Team performance per league and season - gold layer" AS
WITH team_matches AS (
  SELECT league_id, season, home_team_id AS team_id, home_goals AS goals_for, away_goals AS goals_against
  FROM football_scouting.gold.fct_match
  WHERE is_finished
  UNION ALL
  SELECT league_id, season, away_team_id AS team_id, away_goals AS goals_for, home_goals AS goals_against
  FROM football_scouting.gold.fct_match
  WHERE is_finished
)
SELECT
  m.team_id,
  t.team_name,
  t.logo_url,
  m.league_id,
  l.league_name,
  m.season,
  s.season_label,
  COUNT(*) AS played,
  SUM(CASE WHEN goals_for > goals_against THEN 1 ELSE 0 END) AS wins,
  SUM(CASE WHEN goals_for = goals_against THEN 1 ELSE 0 END) AS draws,
  SUM(CASE WHEN goals_for < goals_against THEN 1 ELSE 0 END) AS losses,
  SUM(goals_for) AS goals_for,
  SUM(goals_against) AS goals_against,
  SUM(goals_for) - SUM(goals_against) AS goal_difference,
  SUM(CASE WHEN goals_for > goals_against THEN 3 WHEN goals_for = goals_against THEN 1 ELSE 0 END) AS points
FROM
  team_matches m
  LEFT JOIN football_scouting.gold.dim_team t ON m.team_id = t.team_id
  LEFT JOIN football_scouting.gold.dim_league l ON m.league_id = l.league_id
  LEFT JOIN football_scouting.gold.dim_season s ON m.league_id = s.league_id AND m.season = s.season
GROUP BY ALL;
