-- MAX_BY(column, ingested_at) = "the value from the newest download"
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.dim_league
 -- Dim league deduplicated 
  AS
WITH latest AS (
  SELECT
    league_id,
    MAX_BY(league_name, ingested_at) AS league_name,
    MAX_BY(league_type, ingested_at) AS league_type,
    MAX_BY(country_name, ingested_at) AS country_name,
    MAX_BY(logo_url, ingested_at) AS logo_url,
    MAX_BY(flag_url, ingested_at) AS flag_url
  FROM
    football_scouting.silver.leagues
  GROUP BY
    league_id
)
SELECT
  *,
  CASE
    WHEN country_name IN ('Brazil', 'Argentina', 'Colombia', 'Chile', 'Uruguay', 'Peru', 'Ecuador', 'Paraguay') THEN 'South America'
    WHEN country_name IN ('USA', 'Mexico', 'Canada', 'Costa-Rica') THEN 'North America'
    WHEN country_name IN ('Japan', 'Saudi-Arabia', 'South-Korea', 'China', 'Qatar', 'Australia') THEN 'Asia & Oceania'
    WHEN country_name IN ('Egypt', 'Morocco', 'South-Africa', 'Nigeria', 'Tunisia', 'Algeria') THEN 'Africa'
    WHEN country_name = 'World' THEN 'International'
    ELSE 'Europe'
  END AS region
FROM
  latest
ORDER BY
  league_id;
