# Bundesliga Match Intelligence

## 1. Abstract

Bundesliga Match Intelligence is an end-to-end football analytics project developed to analyse historical Bundesliga 1 and Bundesliga 2 match data. The project combines data engineering, SQL analytics, Elo ratings, machine learning and interactive visualisation. It processes historical match data, stores structured information in PostgreSQL, performs analytical queries and provides a Streamlit dashboard for exploring football insights and predictions.

## 2. Introduction

Football generates large amounts of data through matches, goals, team performance and league standings. Analysing this information can help identify performance patterns and understand factors influencing match outcomes. This project uses historical Bundesliga data to build a complete analytics solution, from data extraction to visual reporting.

## 3. Problem Statement

To develop a data-driven analytics system that processes historical Bundesliga match data, analyses team and match performance, estimates team strength, predicts match outcomes and explores championship probabilities through simulations.

## 4. Objectives

- Collect and process historical Bundesliga match data.
- Clean and transform raw match information.
- Store structured data in PostgreSQL.
- Perform SQL-based football analysis.
- Calculate team strength using Elo ratings.
- Build and evaluate match outcome prediction models.
- Estimate championship probabilities using Monte Carlo simulation.
- Develop an interactive Streamlit dashboard.
- Automate ETL workflows using Prefect.

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and modelling |
| Pandas | Data cleaning and transformation |
| PostgreSQL (Neon) | Database storage |
| SQL | Data analysis |
| Scikit-learn | Machine learning |
| Elo Rating System | Team strength estimation |
| Prefect | ETL orchestration |
| Streamlit | Interactive dashboard |
| Plotly | Data visualisation |
| Pytest | Automated testing |
| Google Colab | Development environment |

## 6. Dataset Description

The project uses historical Bundesliga 1 and Bundesliga 2 match data stored in JSON files. The dataset contains 32 league-season files with 306 matches per season, giving a total of 9,792 matches. Additional official league table data is used for validation.

## 7. System Architecture

The project follows an end-to-end data pipeline:

1. Raw JSON match data is collected and stored.
2. Python transformation functions clean and structure the data.
3. Data quality checks validate the transformed records.
4. Validated data is loaded into PostgreSQL.
5. SQL queries generate analytical insights.
6. Elo ratings and machine learning models support match analysis.
7. Monte Carlo simulation estimates championship probabilities.
8. Streamlit presents the results through an interactive dashboard.

## 8. ETL Pipeline Implementation

The ETL pipeline contains three stages:

- Extraction: Reads historical match JSON files.
- Transformation: Extracts match details, teams, scores, dates and venue information, and converts timestamps into UTC.
- Loading: Loads processed records into PostgreSQL after data quality checks.

Prefect is used to orchestrate pipeline execution. Full and incremental execution modes are implemented.

## 9. Database Design

The PostgreSQL database contains 11 physical tables and the fact_team_match view. The database includes dimension tables for leagues, teams and venues, fact tables for matches and goals, and supporting tables for Elo ratings, ETL logs, data quality results, simulations and official table validation.

The database schema and column details are documented in docs/data_dictionary.md. Declared foreign-key relationships are documented in docs/er_diagram.md.

## 10. SQL Analysis

A collection of 18 SQL analyses was implemented. These cover league standings, home and away win percentages, home advantage, goal-scoring patterns, half-time comebacks, late match events, top scorers, stadium attendance, unbeaten streaks, rolling points, promoted teams, Elo ratings, prediction performance and query optimisation.

The analysis also compares computed league points with official standings and checks for differences between recorded goal events and full-time scores.

## 11. Elo Ratings and Machine Learning

An Elo rating system was implemented to estimate team strength over time. The training period covered 2010 to 2018, while 2019 to 2025 was used for testing. The Elo configuration used K = 10 and a home advantage parameter of 50.

A logistic regression model was evaluated for match outcome prediction. The test accuracy was approximately 48.09%. The Brier score was 0.6140, compared with a baseline of 0.6506. The log loss was 1.0242, compared with a baseline of 1.0750.

These evaluation results provide a basis for assessing the predictive performance of the model.

## 12. Monte Carlo Simulation

Monte Carlo simulation was used to estimate championship probabilities for the Bundesliga 2024/25 season after matchday 17. The simulation considered 153 remaining fixtures and ran 10,000 simulations. Bayern Munich received an estimated championship probability of approximately 82.34%, while Bayer Leverkusen received approximately 17.44%.

## 13. Streamlit Dashboard

The interactive dashboard contains seven pages:

1. Time Machine Table: Explores historical league match information.
2. Team Profile: Displays selected team information and performance.
3. Match Predictor: Provides match outcome predictions.
4. Title Race: Displays championship winning probabilities.
5. Home Advantage Lab: Explores home advantage across seasons.
6. Model Report Card: Presents model evaluation information.
7. Data Health: Displays database and pipeline health information.


## Deployment

The Bundesliga Match Intelligence dashboard was successfully deployed using Streamlit Community Cloud and connected to the PostgreSQL database hosted on Neon.

**Live Dashboard:** https://bundesliga-match-intelligence-yedysu6svzz9jgxgjb8bos.streamlit.app/

The deployed application was tested to verify that all seven dashboard pages load and display the expected information.

## 14. Testing and Results

Pytest was used to test data validation and transformation functions. All 15 tests passed successfully, with zero failures.

The pipeline also includes 12 data quality checks. Previously executed validation runs reported that all checks passed.

The database contains 9,792 match records. The SQL analysis and model evaluation provide insights into team performance, match outcomes and prediction quality.

## 15. Challenges Faced

- Handling and transforming multiple historical JSON files.
- Cleaning inconsistent or missing match information.
- Connecting Python applications to the PostgreSQL database.
- Designing SQL queries for complex football analysis.
- Handling team and season information consistently.
- Building and evaluating match prediction models.
- Integrating database results into the Streamlit dashboard.
- Debugging pipeline and testing issues.

These challenges were addressed through data validation, incremental debugging, SQL query testing and automated tests.

## 16. Conclusion

Bundesliga Match Intelligence demonstrates an end-to-end football analytics workflow using data engineering, SQL, machine learning and visualisation. The project processes historical match data, stores it in a relational database, analyses team performance, estimates team strength and presents insights through an interactive dashboard.

## 17. Future Enhancements

- Integrate automatic live match data collection from OpenLigaDB.
- Improve prediction models through additional features and calibration.
- Add more detailed team performance and historical trend visualisations.
- Expand dashboard filters and reporting features.
- Improve automated pipeline monitoring and alerting.