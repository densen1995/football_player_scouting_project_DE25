from pyspark import pipelines as dp
from pyspark.sql.functions import col

from utilities.utils import TEAM_SCHEMA, parse_json


@dp.table(
    name="football_scouting.silver.teams",
    comment="Cleaned teams per league and season - silver layer",
)
@dp.expect_or_drop("team_id_not_null", "team_id IS NOT NULL")
@dp.expect_or_drop("team_name_not_null", "team_name IS NOT NULL")
@dp.expect("founded_is_realistic", "founded IS NULL OR founded BETWEEN 1850 AND 2030")
def teams():
    df = parse_json(spark.readStream.table("football_scouting.bronze.raw_teams"), TEAM_SCHEMA)

    return df.select(
        col("data.team.id").alias("team_id"),
        col("data.team.name").alias("team_name"),
        col("data.team.code").alias("team_code"),
        col("data.team.country").alias("country"),
        col("data.team.founded").alias("founded"),
        col("data.team.logo").alias("logo_url"),
        col("data.venue.name").alias("venue_name"),
        col("data.venue.city").alias("venue_city"),
        col("data.venue.capacity").alias("venue_capacity"),
        "league_id",  # added by the ingestion notebook
        "season",
        "ingested_at",
    )
