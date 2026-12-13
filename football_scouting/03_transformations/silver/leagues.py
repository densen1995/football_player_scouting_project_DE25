from pyspark import pipelines as dp
from pyspark.sql.functions import col

from utilities.utils import LEAGUE_SCHEMA, parse_json


@dp.table(
    name="football_scouting.silver.leagues",
    comment="Cleaned leagues - silver layer",
)
@dp.expect_or_drop("league_id_not_null", "league_id IS NOT NULL")
@dp.expect_or_drop("league_name_not_null", "league_name IS NOT NULL")
def leagues():
    df = parse_json(spark.readStream.table("football_scouting.bronze.raw_leagues"), LEAGUE_SCHEMA)

    return df.select(
        col("data.league.id").alias("league_id"),
        col("data.league.name").alias("league_name"),
        col("data.league.type").alias("league_type"),
        col("data.league.logo").alias("logo_url"),
        col("data.country.name").alias("country_name"),
        col("data.country.code").alias("country_code"),
        col("data.country.flag").alias("flag_url"),
        "ingested_at",
    )
