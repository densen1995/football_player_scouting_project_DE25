-- One row per team.
-- api_teams: teams from the API team lists (silver.teams), with logo and venue.
-- inferred_teams: teams that only appear in player statistics with minutes played
-- (the API put real stats under a team id that is not in its team list - noticed during the EDA).
-- We only know their name, so the other columns are empty and is_inferred = true.
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.dim_team
COMMENT "Dim team deduplicated - gold layer" AS
WITH api_teams AS (
  SELECT
    team_id,
    MAX_BY(team_name, ingested_at) AS team_name,
    MAX_BY(team_code, ingested_at) AS team_code,
    MAX_BY(country, ingested_at) AS country,
    MAX_BY(founded, ingested_at) AS founded,
    MAX_BY(logo_url, ingested_at) AS logo_url,
    MAX_BY(venue_name, ingested_at) AS venue_name,
    MAX_BY(venue_city, ingested_at) AS venue_city,
    MAX_BY(venue_capacity, ingested_at) AS venue_capacity,
    FALSE AS is_inferred
  FROM
    football_scouting.silver.teams
  GROUP BY
    team_id
),
inferred_teams AS (
  SELECT
    s.team_id,
    MAX_BY(s.team_name, s.ingested_at) AS team_name,
    CAST(NULL AS STRING) AS team_code,
    CAST(NULL AS STRING) AS country,
    CAST(NULL AS INT) AS founded,
    CAST(NULL AS STRING) AS logo_url,
    CAST(NULL AS STRING) AS venue_name,
    CAST(NULL AS STRING) AS venue_city,
    CAST(NULL AS INT) AS venue_capacity,
    TRUE AS is_inferred
  FROM
    football_scouting.silver.player_season_stats s
  WHERE
    s.minutes_played > 0
    AND NOT EXISTS (SELECT 1 FROM api_teams a WHERE a.team_id = s.team_id)
  GROUP BY
    s.team_id
)
SELECT * FROM api_teams
UNION ALL
SELECT * FROM inferred_teams
ORDER BY
  team_id;
