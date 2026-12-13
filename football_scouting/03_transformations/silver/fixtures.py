from pyspark import pipelines as dp
from pyspark.sql.functions import col, to_timestamp

from utilities.utils import FIXTURE_SCHEMA, parse_json


@dp.table(
    name="football_scouting.silver.fixtures",
    comment="Cleaned matches (historical + live) - silver layer",
)
@dp.expect_or_drop("fixture_id_not_null", "fixture_id IS NOT NULL")
@dp.expect_or_drop("match_date_valid", "match_datetime IS NOT NULL")
@dp.expect_or_drop("teams_not_null", "home_team_id IS NOT NULL AND away_team_id IS NOT NULL")
@dp.expect("home_and_away_are_different", "home_team_id != away_team_id")
@dp.expect("no_negative_goals", "COALESCE(home_goals, 0) >= 0 AND COALESCE(away_goals, 0) >= 0")
def fixtures():
    df = parse_json(spark.readStream.table("football_scouting.bronze.raw_fixtures"), FIXTURE_SCHEMA)

    return df.select(
        col("data.fixture.id").alias("fixture_id"),
        col("data.league.id").alias("league_id"),
        col("data.league.season").alias("season"),
        col("data.league.round").alias("round"),
        to_timestamp("data.fixture.date").alias("match_datetime"),
        col("data.fixture.referee").alias("referee"),
        col("data.fixture.venue.name").alias("venue_name"),
        col("data.fixture.status.short").alias("status"),  # NS = not started, 1H, HT, 2H, FT = full time ...
        col("data.fixture.status.elapsed").alias("minutes_elapsed"),
        col("data.teams.home.id").alias("home_team_id"),
        col("data.teams.away.id").alias("away_team_id"),
        col("data.goals.home").alias("home_goals"),
        col("data.goals.away").alias("away_goals"),
        "ingested_at",
    )
