from pyspark import pipelines as dp
from pyspark.sql.functions import col, explode, to_date

from utilities.utils import LEAGUE_SCHEMA, parse_json


@dp.table(
    name="football_scouting.silver.seasons",
    comment="One row per league and season (taken from the leagues data) - silver layer",
)
@dp.expect_or_drop("season_not_null", "league_id IS NOT NULL AND season IS NOT NULL")
@dp.expect("end_after_start", "end_date IS NULL OR start_date IS NULL OR end_date >= start_date")
def seasons():
    df = parse_json(spark.readStream.table("football_scouting.bronze.raw_leagues"), LEAGUE_SCHEMA)

    # every league has a list of seasons -> explode = one row per season
    return (
        df.select(col("data.league.id").alias("league_id"), explode("data.seasons").alias("s"), "ingested_at")
        .select(
            "league_id",
            col("s.year").alias("season"),
            to_date("s.start").alias("start_date"),
            to_date("s.end").alias("end_date"),
            col("s.current").alias("is_current"),
            "ingested_at",
        )
    )
