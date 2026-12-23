
# Bundesliga Match Intelligence

## Project Overview
An end-to-end football analytics project analysing Bundesliga 1 and Bundesliga 2 match data using Python, SQL, Elo ratings and machine learning.

## Objectives
- Analyse historical Bundesliga matches.
- Store match data in PostgreSQL.
- Perform SQL-based football analytics.
- Calculate team strength using Elo ratings.
- Predict match outcomes.
- Simulate championship probabilities.
- Build an interactive Streamlit dashboard.
- Automate ETL workflows using Prefect.

## Technologies Used
- Python and Pandas
- PostgreSQL (Neon)
- SQL
- Scikit-learn
- Elo Rating System
- Prefect
- Streamlit
- Plotly
- Pytest
- Google Colab

## Project Structure
- app/ : Streamlit dashboard
- data/raw/ : Raw match JSON files
- data/processed/ : Processed data
- data/official_tables/ : Official league tables
- sql/ : SQL analysis queries
- src/ : ETL and processing modules
- tests/ : Automated tests
- docs/ : Project documentation

## ETL Pipeline
1. Extract match data from JSON files.
2. Transform and clean the data using Python.
3. Perform data quality checks.
4. Load the validated data into PostgreSQL.
5. Orchestrate the pipeline using Prefect.

## SQL Analysis
The project contains 18 SQL analyses covering league standings, home advantage, goal patterns, comebacks, late goals, scorers, attendance, Elo ratings and query performance.

## Machine Learning
Elo ratings and machine learning models are used to analyse team strength and predict match outcomes. Monte Carlo simulation estimates championship probabilities.

## Dashboard
The Streamlit dashboard includes:
1. Time Machine Table
2. Team Profile
3. Match Predictor
4. Title Race
5. Home Advantage Lab
6. Model Report Card
7. Data Health

## Testing
Automated tests are performed using Pytest.

Current result: 15 tests passed, 0 failed.

Run tests:
python -m pytest tests/test_bundesliga.py -v

## Conclusion
This project combines data engineering, SQL analytics, machine learning and visualisation to provide insights into Bundesliga football performance.
