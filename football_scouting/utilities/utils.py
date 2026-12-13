"""
Helpers used by the silver transformations.

The SCHEMAS describe what the API-Football JSON looks like. from_json() uses them to turn
the raw JSON text from bronze into real columns. Only list the fields needed -
everything else in the JSON is ignored.
Words like `date`, `end` or `on` are SQL keywords, so they are written with backticks.
"""

from pyspark.sql.functions import col, from_json, lit, regexp_extract, when

# /leagues  ->  {"league": {...}, "country": {...}, "seasons": [...]}
LEAGUE_SCHEMA = """
    league STRUCT<id: BIGINT, name: STRING, type: STRING, logo: STRING>,
    country STRUCT<name: STRING, code: STRING, flag: STRING>,
    seasons ARRAY<STRUCT<year: INT, `start`: STRING, `end`: STRING, `current`: BOOLEAN>>
"""

# /teams  ->  {"team": {...}, "venue": {...}}
TEAM_SCHEMA = """
    team STRUCT<id: BIGINT, name: STRING, code: STRING, country: STRING, founded: INT, national: BOOLEAN, logo: STRING>,
    venue STRUCT<id: BIGINT, name: STRING, city: STRING, capacity: INT>
"""

# /players  ->  {"player": {...}, "statistics": [ {one entry per team the player played for} ]}
# Note: "appearences" is spelled like this in the API.
PLAYER_SCHEMA = """
    player STRUCT<
        id: BIGINT, name: STRING, firstname: STRING, lastname: STRING,
        birth: STRUCT<`date`: STRING, place: STRING, country: STRING>,
        nationality: STRING, height: STRING, weight: STRING, injured: BOOLEAN, photo: STRING
    >,
    statistics ARRAY<STRUCT<
        team: STRUCT<id: BIGINT, name: STRING, logo: STRING>,
        league: STRUCT<id: BIGINT, name: STRING, country: STRING, season: INT>,
        games: STRUCT<appearences: INT, lineups: INT, minutes: INT, position: STRING, rating: STRING>,
        shots: STRUCT<total: INT, `on`: INT>,
        goals: STRUCT<total: INT, conceded: INT, assists: INT, saves: INT>,
        passes: STRUCT<total: INT, `key`: INT, accuracy: STRING>,
        tackles: STRUCT<total: INT, blocks: INT, interceptions: INT>,
        duels: STRUCT<total: INT, won: INT>,
        dribbles: STRUCT<attempts: INT, success: INT>,
        cards: STRUCT<yellow: INT, yellowred: INT, red: INT>
    >>
"""

# /fixtures  ->  {"fixture": {...}, "league": {...}, "teams": {...}, "goals": {...}}
FIXTURE_SCHEMA = """
    fixture STRUCT<
        id: BIGINT, referee: STRING, `date`: STRING,
        venue: STRUCT<id: BIGINT, name: STRING, city: STRING>,
        status: STRUCT<`long`: STRING, short: STRING, elapsed: INT>
    >,
    league STRUCT<id: BIGINT, name: STRING, season: INT, round: STRING>,
    teams STRUCT<
        home: STRUCT<id: BIGINT, name: STRING, logo: STRING, winner: BOOLEAN>,
        away: STRUCT<id: BIGINT, name: STRING, logo: STRING, winner: BOOLEAN>
    >,
    goals STRUCT<home: INT, away: INT>
"""


def parse_json(df, schema):
    """Turn the raw_json text column into a struct column called `data`."""
    return df.withColumn("data", from_json(col("raw_json"), schema))


def first_number(column_name):
    """'180 cm' -> 180, '7.1125' -> 7.1125, '85%' -> 85. Returns NULL if there is no number."""
    number_text = regexp_extract(col(column_name), r"(\d+(\.\d+)?)", 1)
    return when(number_text == "", lit(None)).otherwise(number_text).cast("double")
