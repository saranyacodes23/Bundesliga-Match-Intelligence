
from pathlib import Path
from datetime import datetime, timezone
from sqlalchemy import text

from src.extract.extract_data import extract_raw_matches
from src.transform.transform_data import transform_matches
from src.quality.quality_checks import (
    run_quality_checks,
    save_quality_results
)
from src.load.load_data import (
    load_matches,
    get_incremental_matches
)

BASE_DIR = Path("/content/drive/MyDrive/Bundesliga_Match_Intelligence")
RAW_DIR = BASE_DIR / "data" / "raw"


def run_pipeline(engine, mode="full"):

    if mode not in ("full", "incremental"):
        raise ValueError("Mode must be full or incremental")

    started_at = datetime.now(timezone.utc)
    rows_extracted = 0
    rows_loaded = 0
    status = "RUNNING"
    error_message = None
    run_id = None

    try:
        with engine.begin() as conn:
            result = conn.execute(text("""
                INSERT INTO public.etl_run_log
                (pipeline_step, started_at, status)
                VALUES (:step, :started, 'RUNNING')
                RETURNING run_id
            """), {
                "step": f"Bundesliga ETL - {mode}",
                "started": started_at
            })
            run_id = result.scalar_one()

        print("Pipeline Run ID:", run_id)
        print("Mode:", mode)

        print("\nSTEP 1: Extracting data...")
        raw_data = extract_raw_matches(RAW_DIR)
        rows_extracted = sum(len(x) for x in raw_data.values())

        print("\nSTEP 2: Transforming data...")
        matches_df = transform_matches(raw_data)

        if mode == "incremental":
            load_df = get_incremental_matches(matches_df, engine)
        else:
            load_df = matches_df

        print("Total records:", len(matches_df))
        print("Records selected for loading:", len(load_df))

        print("\nSTEP 3: Running 12 quality checks...")
        results = run_quality_checks(matches_df, engine)

        for check, count in results.items():
            print(
                check, ":", count,
                "- PASS" if count == 0 else "- FAIL"
            )

        save_quality_results(engine, run_id, results)

        if any(count != 0 for count in results.values()):
            raise ValueError("Data quality checks failed.")

        print("\nSTEP 4: Loading PostgreSQL...")

        if not load_df.empty:
            rows_loaded = load_matches(load_df, engine)

        print("Records processed:", rows_loaded)

        status = "SUCCESS"
        return matches_df, results

    except Exception as error:
        status = "FAILED"
        error_message = str(error)
        raise

    finally:
        if run_id is not None:
            with engine.begin() as conn:
                conn.execute(text("""
                    UPDATE public.etl_run_log
                    SET finished_at = :finished,
                        status = :status,
                        rows_extracted = :extracted,
                        rows_loaded = :loaded,
                        error_message = :error
                    WHERE run_id = :run_id
                """), {
                    "finished": datetime.now(timezone.utc),
                    "status": status,
                    "extracted": rows_extracted,
                    "loaded": rows_loaded,
                    "error": error_message,
                    "run_id": run_id
                })

        print("\nPipeline execution status:", status)
