
from sqlalchemy import text


def run_quality_checks(df, engine):

    results = {}

    # 1. Duplicate match IDs
    results["No duplicate match IDs"] = int(
        df["match_id"].duplicated().sum()
    )

    # 2. Missing full-time scores
    results["Missing full-time scores"] = int(
        df[["home_goals_ft", "away_goals_ft"]]
        .isna().any(axis=1).sum()
    )

    # 3. Negative match scores
    results["Negative match scores"] = int(
        ((df["home_goals_ft"] < 0) |
         (df["away_goals_ft"] < 0)).sum()
    )

    # 4. Home and away teams must be different
    results["Home and away teams must be different"] = int(
        (df["home_team_id"] == df["away_team_id"]).sum()
    )

    # 5. Missing kickoff dates
    results["Kickoff date must not be NULL"] = int(
        df["kickoff_utc"].isna().sum()
    )

    # 6. Complete seasons must contain 306 matches
    season_counts = df.groupby(
        ["league_shortcut", "season_start_year"]
    ).size()

    results["Complete seasons must contain 306 matches"] = int(
        (season_counts != 306).sum()
    )

    # 7. Each team must play 34 matches per complete season
    team_count_query = """
    WITH complete_seasons AS (
        SELECT league_shortcut, season_start_year
        FROM public.fact_match
        GROUP BY league_shortcut, season_start_year
        HAVING COUNT(*) = 306
    ),
    appearances AS (
        SELECT league_shortcut, season_start_year, home_team_id AS team_id
        FROM public.fact_match
        UNION ALL
        SELECT league_shortcut, season_start_year, away_team_id AS team_id
        FROM public.fact_match
    ),
    team_matches AS (
        SELECT a.league_shortcut, a.season_start_year,
               a.team_id, COUNT(*) AS matches_played
        FROM appearances a
        JOIN complete_seasons c
          ON a.league_shortcut = c.league_shortcut
         AND a.season_start_year = c.season_start_year
        GROUP BY a.league_shortcut, a.season_start_year, a.team_id
    )
    SELECT COUNT(*)
    FROM team_matches
    WHERE matches_played != 34;
    """

    # 8. Elo ratings must be between 1000 and 2200
    elo_query = """
    SELECT COUNT(*)
    FROM public.elo_rating
    WHERE rating_before < 1000
       OR rating_before > 2200
       OR rating_after < 1000
       OR rating_after > 2200
       OR rating_before IS NULL
       OR rating_after IS NULL;
    """

    # 9. Computed points must match official points
    points_query = """
    SELECT COUNT(*)
    FROM public.table_validation
    WHERE computed_points IS NULL
       OR official_points IS NULL
       OR computed_points != official_points;
    """

    # 10. Championship probabilities must be between 0 and 100
    probability_query = """
    SELECT COUNT(*)
    FROM public.sim_results
    WHERE championship_probability < 0
       OR championship_probability > 100
       OR championship_probability IS NULL;
    """

    # 11. Championship probabilities must sum to 100 per league-season
    probability_sum_query = """
    SELECT COUNT(*)
    FROM (
        SELECT league_shortcut, season_start_year,
               SUM(championship_probability) AS total_probability
        FROM public.sim_results
        GROUP BY league_shortcut, season_start_year
        HAVING ABS(SUM(championship_probability) - 100) > 0.01
    ) AS invalid_groups;
    """

    # 12. Every match must reference valid teams
    team_reference_query = """
    SELECT COUNT(*)
    FROM public.fact_match m
    LEFT JOIN public.dim_team h
        ON m.home_team_id = h.team_id
    LEFT JOIN public.dim_team a
        ON m.away_team_id = a.team_id
    WHERE h.team_id IS NULL
       OR a.team_id IS NULL;
    """

    with engine.connect() as conn:

        results[
            "Each team must play 34 matches per complete season"
        ] = int(conn.execute(text(team_count_query)).scalar_one())

        results[
            "Elo ratings must be between 1000 and 2200"
        ] = int(conn.execute(text(elo_query)).scalar_one())

        results[
            "Computed points must match official points"
        ] = int(conn.execute(text(points_query)).scalar_one())

        results[
            "Championship probabilities must be between 0 and 100"
        ] = int(conn.execute(text(probability_query)).scalar_one())

        results[
            "Championship probabilities must sum to 100 per simulation"
        ] = int(conn.execute(text(probability_sum_query)).scalar_one())

        results[
            "Every match must reference valid teams"
        ] = int(conn.execute(text(team_reference_query)).scalar_one())

    return results


def save_quality_results(engine, run_id, results):

    table_mapping = {
        "No duplicate match IDs": "fact_match",
        "Missing full-time scores": "fact_match",
        "Negative match scores": "fact_match",
        "Home and away teams must be different": "fact_match",
        "Kickoff date must not be NULL": "fact_match",
        "Complete seasons must contain 306 matches": "fact_match",
        "Each team must play 34 matches per complete season": "fact_match",
        "Elo ratings must be between 1000 and 2200": "elo_rating",
        "Computed points must match official points": "table_validation",
        "Championship probabilities must be between 0 and 100": "sim_results",
        "Championship probabilities must sum to 100 per simulation": "sim_results",
        "Every match must reference valid teams": "fact_match"
    }

    with engine.begin() as conn:

        for rule_name, failed_rows in results.items():

            conn.execute(text("""
                INSERT INTO public.dq_results
                (
                    run_id,
                    rule_name,
                    table_name,
                    severity,
                    passed,
                    failed_rows
                )
                VALUES
                (
                    :run_id,
                    :rule_name,
                    :table_name,
                    'ERROR',
                    :passed,
                    :failed_rows
                )
            """), {
                "run_id": run_id,
                "rule_name": rule_name,
                "table_name": table_mapping[rule_name],
                "passed": failed_rows == 0,
                "failed_rows": failed_rows
            })
