CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.dim_team
-- Dim team deduplicated 
 AS
SELECT
  team_id,
  MAX_BY(team_name, ingested_at) AS team_name,
  MAX_BY(team_code, ingested_at) AS team_code,
  MAX_BY(country, ingested_at) AS country,
  MAX_BY(founded, ingested_at) AS founded,
  MAX_BY(logo_url, ingested_at) AS logo_url,
  MAX_BY(venue_name, ingested_at) AS venue_name,
  MAX_BY(venue_city, ingested_at) AS venue_city,
  MAX_BY(venue_capacity, ingested_at) AS venue_capacity
FROM
  football_scouting.silver.teams
GROUP BY
  team_id
ORDER BY
  team_id;
