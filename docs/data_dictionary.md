# Database Data Dictionary

## Overview

This document describes the PostgreSQL database used in the Bundesliga Match Intelligence project.

The database contains 11 tables and 86 columns.

## dim_league

Stores league information and competition tiers.

| Column | Data Type | Nullable |
|---|---|---|
| league_shortcut | character varying | NO |
| league_name | character varying | NO |
| tier | smallint | NO |

## dim_team

Stores team details.

| Column | Data Type | Nullable |
|---|---|---|
| team_id | integer | NO |
| team_name | character varying | NO |
| short_name | character varying | YES |
| icon_url | character varying | YES |

## dim_venue

Stores stadium and venue details.

| Column | Data Type | Nullable |
|---|---|---|
| venue_id | integer | NO |
| city | character varying | YES |
| stadium | character varying | YES |

## dq_results

Stores data quality check results.

| Column | Data Type | Nullable |
|---|---|---|
| check_id | bigint | NO |
| run_id | bigint | YES |
| rule_name | character varying | NO |
| table_name | character varying | NO |
| severity | character varying | NO |
| passed | boolean | NO |
| failed_rows | integer | NO |
| checked_at | timestamp with time zone | NO |

## elo_rating

Stores team Elo ratings over time.

| Column | Data Type | Nullable |
|---|---|---|
| team_id | integer | NO |
| match_id | integer | NO |
| rating_before | double precision | NO |
| rating_after | double precision | NO |
| k_factor | double precision | NO |

## etl_run_log

Tracks ETL pipeline executions.

| Column | Data Type | Nullable |
|---|---|---|
| run_id | bigint | NO |
| pipeline_step | character varying | NO |
| started_at | timestamp with time zone | NO |
| finished_at | timestamp with time zone | YES |
| status | character varying | NO |
| rows_extracted | integer | YES |
| rows_loaded | integer | YES |
| watermark | text | YES |
| error_message | text | YES |

## fact_goal

Stores individual goal events.

| Column | Data Type | Nullable |
|---|---|---|
| goal_id | integer | NO |
| match_id | integer | YES |
| minute | smallint | YES |
| scorer_id | integer | YES |
| scorer_name | character varying | YES |
| score_home_after | smallint | NO |
| score_away_after | smallint | NO |
| is_penalty | boolean | NO |
| is_own_goal | boolean | NO |
| is_overtime | boolean | NO |

## fact_match

Stores match-level information and results.

| Column | Data Type | Nullable |
|---|---|---|
| match_id | integer | NO |
| league_shortcut | character varying | YES |
| season_start_year | smallint | NO |
| matchday | smallint | NO |
| kickoff_utc | timestamp with time zone | NO |
| home_team_id | integer | YES |
| away_team_id | integer | YES |
| home_goals_ht | smallint | YES |
| away_goals_ht | smallint | YES |
| home_goals_ft | smallint | YES |
| away_goals_ft | smallint | YES |
| is_finished | boolean | NO |
| attendance | integer | YES |
| venue_id | integer | YES |
| last_update_utc | timestamp with time zone | YES |

## fact_team_match

Database table.

| Column | Data Type | Nullable |
|---|---|---|
| match_id | integer | YES |
| league_shortcut | character varying | YES |
| season_start_year | smallint | YES |
| kickoff_utc | timestamp with time zone | YES |
| team_id | integer | YES |
| opponent_id | integer | YES |
| goals_for | smallint | YES |
| goals_against | smallint | YES |

## sim_results

Stores championship simulation results.

| Column | Data Type | Nullable |
|---|---|---|
| league_shortcut | character varying | NO |
| season_start_year | integer | NO |
| team_id | integer | NO |
| simulations | integer | NO |
| championship_probability | double precision | NO |

## stg_fact_goal

Staging table for goal event data.

| Column | Data Type | Nullable |
|---|---|---|
| goal_id | bigint | YES |
| match_id | bigint | YES |
| minute | double precision | YES |
| scorer_id | bigint | YES |
| scorer_name | text | YES |
| score_home_after | double precision | YES |
| score_away_after | double precision | YES |
| is_penalty | boolean | YES |
| is_own_goal | boolean | YES |
| is_overtime | boolean | YES |

## table_validation

Stores comparisons between computed and official league table points.

| Column | Data Type | Nullable |
|---|---|---|
| league_shortcut | character varying | NO |
| season_start_year | smallint | NO |
| team_id | integer | NO |
| official_points | integer | NO |
| computed_points | integer | NO |
| points_diff | integer | NO |

