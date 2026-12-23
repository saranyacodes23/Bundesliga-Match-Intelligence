
from prefect import flow, task
from prefect.cache_policies import NO_CACHE

from src.run_pipeline import run_pipeline


@task(
    name="Run Bundesliga ETL Pipeline",
    retries=3,
    retry_delay_seconds=5,
    cache_policy=NO_CACHE
)
def execute_etl(engine, mode):
    return run_pipeline(engine, mode=mode)


@flow(name="Bundesliga Match Intelligence ETL")
def bundesliga_flow(engine, mode="full"):

    print("Starting Bundesliga Prefect Flow...")
    print("Execution mode:", mode)

    result = execute_etl(engine, mode)

    print("Bundesliga ETL Flow Completed Successfully!")

    return result
