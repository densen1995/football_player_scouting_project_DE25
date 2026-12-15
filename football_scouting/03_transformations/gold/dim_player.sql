
CREATE OR REFRESH MATERIALIZED VIEW football_scouting.gold.dim_player
-- Dim player deduplicated, with photo url
AS
SELECT
  player_id,
  MAX_BY(player_name, ingested_at) AS player_name,
  MAX_BY(first_name, ingested_at) AS first_name,
  MAX_BY(last_name, ingested_at) AS last_name,
  MAX_BY(birth_date, ingested_at) AS birth_date,
  -- Data quality: some birth dates in the API are wrong (e.g. 1900-01-01 or in the future).
  -- An age outside 14-50 is not realistic for a professional player, so it becomes NULL (unknown).
  CASE
    WHEN FLOOR(DATEDIFF(CURRENT_DATE(), MAX_BY(birth_date, ingested_at)) / 365.25) BETWEEN 14 AND 50
      THEN FLOOR(DATEDIFF(CURRENT_DATE(), MAX_BY(birth_date, ingested_at)) / 365.25)
  END AS age,
  MAX_BY(birth_country, ingested_at) AS birth_country,
  MAX_BY(nationality, ingested_at) AS nationality,
  MAX_BY(height_cm, ingested_at) AS height_cm,
  MAX_BY(weight_kg, ingested_at) AS weight_kg,
  MAX_BY(position, season) AS position,   -- position in the newest season
  MAX_BY(photo_url, ingested_at) AS photo_url
FROM
  football_scouting.silver.player_season_stats
GROUP BY
  player_id
ORDER BY
  player_id;