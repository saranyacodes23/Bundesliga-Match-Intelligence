# Bundesliga Match Intelligence

## Project Overview
Bundesliga Match Intelligence is an end-to-end football analytics project analysing historical Bundesliga 1 and Bundesliga 2 match data using Python, SQL, Elo ratings, machine learning and interactive visualisation.

## Live Dashboard
https://bundesliga-match-intelligence-yedysu6svzz9jgxgjb8bos.streamlit.app/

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
- app/ - Streamlit dashboard
- data/raw/ - Raw match JSON files
- data/processed/ - Processed data
- data/official_tables/ - Official league tables
- sql/ - SQL analysis queries
- src/ - ETL and processing modules
- tests/ - Automated tests
- docs/ - Project documentation and screenshots

## ETL Pipeline
1. Extract match data from JSON files.
2. Transform and clean the data using Python.
3. Perform data quality checks.
4. Load validated data into PostgreSQL.
5. Orchestrate the pipeline using Prefect.

## SQL Analysis
The project contains 18 SQL analyses covering league standings, home advantage, goal patterns, comebacks, late goals, scorers, attendance, Elo ratings and query performance.

## Machine Learning
Elo ratings and logistic regression are used to analyse team strength and predict match outcomes. Monte Carlo simulation estimates championship probabilities.

## Dashboard Features
1. Time Machine Table
2. Team Profile
3. Match Predictor
4. Title Race
5. Home Advantage Lab
6. Model Report Card
7. Data Health

## Testing
15 tests passed, 0 failed.

Run tests:
python -m pytest tests/test_bundesliga.py -v

## Running the Project Locally
1. Clone the repository.
2. Install dependencies using pip install -r requirements.txt.
3. Configure NEON_DATABASE_URL securely.
4. Run streamlit run app/dashboard.py.

## Documentation
See the docs/ folder for the project report, data dictionary, ER diagram and dashboard screenshots.

## Conclusion
This project combines data engineering, SQL analytics, machine learning and visualisation to provide insights into Bundesliga football performance.
