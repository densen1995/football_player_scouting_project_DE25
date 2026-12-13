from pyspark import pipelines as dp
from pyspark.sql.functions import coalesce, col, explode, lit, to_date

from utilities.utils import PLAYER_SCHEMA, first_number, parse_json


@dp.table(
    name="football_scouting.silver.player_season_stats",
    comment="One row per player, team, league and season with profile + statistics - silver layer",
)
@dp.expect_or_drop("player_id_not_null", "player_id IS NOT NULL")
@dp.expect_or_drop("player_name_not_null", "player_name IS NOT NULL")
@dp.expect_or_drop("team_and_season_not_null", "team_id IS NOT NULL AND league_id IS NOT NULL AND season IS NOT NULL")
@dp.expect_or_drop("no_negative_stats", "minutes_played >= 0 AND goals >= 0 AND assists >= 0")
@dp.expect("minutes_are_realistic", "minutes_played <= 6000")
@dp.expect("rating_between_0_and_10", "rating IS NULL OR rating BETWEEN 0 AND 10")
def player_season_stats():
    df = parse_json(spark.readStream.table("football_scouting.bronze.raw_players"), PLAYER_SCHEMA)

    # a player has one statistics entry per team -> explode = one row per entry
    df = df.select("data.player", explode("data.statistics").alias("stats"), "ingested_at")

    # the stats are missing (NULL) when a player did not play -> use 0 instead
    def stat(path):
        return coalesce(col(path), lit(0))

    return df.select(
        # player profile
        col("player.id").alias("player_id"),
        col("player.name").alias("player_name"),
        col("player.firstname").alias("first_name"),
        col("player.lastname").alias("last_name"),
        to_date("player.birth.date").alias("birth_date"),
        col("player.birth.country").alias("birth_country"),
        col("player.nationality").alias("nationality"),
        first_number("player.height").cast("int").alias("height_cm"),
        first_number("player.weight").cast("int").alias("weight_kg"),
        col("player.photo").alias("photo_url"),
        # where and when
        col("stats.team.id").alias("team_id"),
        col("stats.team.name").alias("team_name"),
        col("stats.league.id").alias("league_id"),
        col("stats.league.season").alias("season"),
        col("stats.games.position").alias("position"),
        # statistics
        stat("stats.games.appearences").alias("appearances"),
        stat("stats.games.lineups").alias("starts"),
        stat("stats.games.minutes").alias("minutes_played"),
        first_number("stats.games.rating").alias("rating"),
        stat("stats.goals.total").alias("goals"),
        stat("stats.goals.assists").alias("assists"),
        stat("stats.shots.total").alias("shots"),
        stat("stats.shots.on").alias("shots_on_target"),
        stat("stats.passes.total").alias("passes"),
        stat("stats.passes.key").alias("key_passes"),
        first_number("stats.passes.accuracy").alias("passes_accuracy_raw"),
        stat("stats.tackles.total").alias("tackles"),
        stat("stats.tackles.interceptions").alias("interceptions"),
        stat("stats.duels.total").alias("duels"),
        stat("stats.duels.won").alias("duels_won"),
        stat("stats.dribbles.attempts").alias("dribble_attempts"),
        stat("stats.dribbles.success").alias("successful_dribbles"),
        stat("stats.goals.saves").alias("saves"),
        stat("stats.goals.conceded").alias("goals_conceded"),
        stat("stats.cards.yellow").alias("yellow_cards"),
        (stat("stats.cards.red") + stat("stats.cards.yellowred")).alias("red_cards"),
        "ingested_at",
    )
