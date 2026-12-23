
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values


def load_matches(df, engine):
    """Fast bulk upsert of match records."""

    if df.empty:
        return 0

    columns = [
        "match_id", "league_shortcut", "season_start_year",
        "matchday", "kickoff_utc", "home_team_id", "away_team_id",
        "home_goals_ht", "away_goals_ht", "home_goals_ft",
        "away_goals_ft", "is_finished", "attendance", "venue_id",
        "last_update_utc"
    ]

    data = df[columns].astype(object).where(
        df[columns].notna(), None
    )

    records = list(data.itertuples(index=False, name=None))

    query = """
        INSERT INTO public.fact_match (
            match_id, league_shortcut, season_start_year,
            matchday, kickoff_utc, home_team_id, away_team_id,
            home_goals_ht, away_goals_ht, home_goals_ft,
            away_goals_ft, is_finished, attendance, venue_id,
            last_update_utc
        )
        VALUES %s
        ON CONFLICT (match_id)
        DO UPDATE SET
            matchday = EXCLUDED.matchday,
            kickoff_utc = EXCLUDED.kickoff_utc,
            home_team_id = EXCLUDED.home_team_id,
            away_team_id = EXCLUDED.away_team_id,
            home_goals_ht = EXCLUDED.home_goals_ht,
            away_goals_ht = EXCLUDED.away_goals_ht,
            home_goals_ft = EXCLUDED.home_goals_ft,
            away_goals_ft = EXCLUDED.away_goals_ft,
            is_finished = EXCLUDED.is_finished,
            attendance = EXCLUDED.attendance,
            venue_id = EXCLUDED.venue_id,
            last_update_utc = EXCLUDED.last_update_utc;
    """

    raw_conn = engine.raw_connection()

    try:
        cursor = raw_conn.cursor()
        execute_values(cursor, query, records, page_size=2000)
        raw_conn.commit()
        cursor.close()
    except Exception:
        raw_conn.rollback()
        raise
    finally:
        raw_conn.close()

    return len(records)


def get_incremental_matches(df, engine):

    existing = pd.read_sql(
        "SELECT match_id, last_update_utc FROM public.fact_match",
        engine
    )

    existing["last_update_utc"] = pd.to_datetime(
        existing["last_update_utc"], utc=True, errors="coerce"
    )

    source = df.copy()

    source["last_update_utc"] = pd.to_datetime(
        source["last_update_utc"], utc=True, errors="coerce"
    )

    comparison = source.merge(
        existing,
        on="match_id",
        how="left",
        suffixes=("_source", "_db"),
        indicator=True
    )

    is_new = comparison["_merge"] == "left_only"

    db_missing_source_available = (
        (comparison["_merge"] == "both")
        & comparison["last_update_utc_db"].isna()
        & comparison["last_update_utc_source"].notna()
    )

    source_newer = (
        (comparison["_merge"] == "both")
        & comparison["last_update_utc_source"].notna()
        & comparison["last_update_utc_db"].notna()
        & (
            comparison["last_update_utc_source"]
            > comparison["last_update_utc_db"]
        )
    )

    changed_ids = comparison.loc[
        is_new | db_missing_source_available | source_newer,
        "match_id"
    ]

    return source[source["match_id"].isin(changed_ids)].copy()
