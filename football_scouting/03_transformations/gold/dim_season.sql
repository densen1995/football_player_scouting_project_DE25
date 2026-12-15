CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.dim_season

-- Dim season (one row per league and season) 

 AS
WITH latest AS (
  SELECT
    league_id,
    season,
    MAX_BY(start_date, ingested_at) AS start_date,
    MAX_BY(end_date, ingested_at) AS end_date,
    MAX_BY(is_current, ingested_at) AS is_current
  FROM
    football_scouting.silver.seasons
  GROUP BY
    league_id, season
)
SELECT
  *,
  -- "2023/24" for leagues played over two years, "2023" for calendar-year leagues like MLS
  CASE
    WHEN YEAR(start_date) = YEAR(end_date) THEN CAST(season AS STRING)
    ELSE CONCAT(season, '/', RIGHT(CAST(season + 1 AS STRING), 2))
  END AS season_label
FROM
  latest
ORDER BY
  league_id, season;
