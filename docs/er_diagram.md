# Entity Relationship Diagram

## Bundesliga Match Intelligence Database

```mermaid
erDiagram
    DIM_LEAGUE ||--o{ FACT_MATCH : contains
    DIM_TEAM ||--o{ FACT_MATCH : home_team
    DIM_TEAM ||--o{ FACT_MATCH : away_team
    DIM_VENUE ||--o{ FACT_MATCH : hosted_at
    FACT_MATCH ||--o{ FACT_GOAL : contains
    FACT_MATCH ||--o{ ELO_RATING : associated_with
    DIM_TEAM ||--o{ ELO_RATING : receives
    ETL_RUN_LOG ||--o{ DQ_RESULTS : records
    DIM_TEAM ||--o{ SIM_RESULTS : participates
    DIM_TEAM ||--o{ TABLE_VALIDATION : validated
    DIM_LEAGUE ||--o{ TABLE_VALIDATION : validates
```

## Main Tables

- dim_league: Stores league information.
- dim_team: Stores team information.
- dim_venue: Stores stadium information.
- fact_match: Stores match details and results.
- fact_goal: Stores individual goal events.
- elo_rating: Stores team Elo ratings.
- etl_run_log: Tracks ETL executions.
- dq_results: Stores data quality results.
- sim_results: Stores championship simulation results.
- table_validation: Stores official versus computed points.
- stg_fact_goal: Staging table for goal data.
- fact_team_match: View used for team-level match analysis.

## Relationships

The fact_match table connects leagues, teams, and venues. Goal events and Elo ratings are associated with matches. Data quality results are connected to ETL runs. Simulation and validation results are associated with teams and leagues.

## Note

The diagram shows declared foreign-key relationships. The staging table and fact_team_match view are included but are not shown as foreign-key relationships.