
import streamlit as st
import pandas as pd
import plotly.express as px
import os
from sqlalchemy import create_engine, text

st.set_page_config(
    page_title="Bundesliga Match Intelligence",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Bundesliga Match Intelligence")
st.caption("Elo Ratings | Season Simulations | Home Advantage")

# Database connection
DATABASE_URL = None

try:
    DATABASE_URL = st.secrets.get("NEON_DATABASE_URL")
except Exception:
    pass

if not DATABASE_URL:
    try:
        from google.colab import userdata
        DATABASE_URL = userdata.get("NEON_DATABASE_URL")
    except Exception:
        DATABASE_URL = os.getenv("NEON_DATABASE_URL")

if not DATABASE_URL:
    st.error("Database URL not found. Configure NEON_DATABASE_URL in Streamlit Secrets.")
    st.stop()

@st.cache_resource
def get_engine():
    db_url = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )
    return create_engine(db_url, pool_pre_ping=True)

engine = get_engine()

@st.cache_data(ttl=300)
def load_data(query):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)

# Sidebar
page = st.sidebar.radio(
    "Select Page",
    [
        "Time Machine Table",
        "Team Profile",
        "Match Predictor",
        "Title Race",
        "Home Advantage Lab",
        "Model Report Card",
        "Data Health"
    ]
)

# 1. TIME MACHINE TABLE
if page == "Time Machine Table":
    st.header("Historical Match Analysis")

    league = st.selectbox("League", ["bl1", "bl2"])
    season = st.number_input("Season", 2010, 2025, 2024)

    query = """
        SELECT *
        FROM public.fact_match
        WHERE league_shortcut = :league
        AND season_start_year = :season
        ORDER BY kickoff_utc
    """

    with engine.connect() as conn:
        df = pd.read_sql(
            text(query), conn,
            params={"league": league, "season": int(season)}
        )

    st.metric("Total Matches", len(df))
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        df["total_goals"] = df["home_goals_ft"] + df["away_goals_ft"]
        st.plotly_chart(
            px.histogram(df, x="total_goals",
                         title="Goals per Match"),
            use_container_width=True
        )

# 2. TEAM PROFILE
elif page == "Team Profile":
    st.header("Team Profile")

    teams = load_data("""
        SELECT team_id, team_name
        FROM public.dim_team
        ORDER BY team_name
    """)

    if not teams.empty:
        team = st.selectbox("Select Team", teams["team_name"])
        team_id = int(
            teams.loc[teams["team_name"] == team, "team_id"].iloc[0]
        )

        query = """
            SELECT COUNT(*) AS matches,
            SUM(CASE
                WHEN home_team_id = :tid AND home_goals_ft > away_goals_ft THEN 3
                WHEN away_team_id = :tid AND away_goals_ft > home_goals_ft THEN 3
                WHEN home_goals_ft = away_goals_ft THEN 1
                ELSE 0 END) AS points
            FROM public.fact_match
            WHERE (home_team_id = :tid OR away_team_id = :tid)
            AND is_finished = TRUE
        """

        with engine.connect() as conn:
            stats = pd.read_sql(
                text(query), conn, params={"tid": team_id}
            )

        st.metric("Matches Played", int(stats.iloc[0]["matches"]))
        st.metric("Points", int(stats.iloc[0]["points"] or 0))

# 3. MATCH PREDICTOR
elif page == "Match Predictor":
    import math

    st.header("Elo-Based Match Predictor")
    st.info("Elo-adjusted Poisson approximation using historical league goal rates.")

    league = st.selectbox("Select League", ["bl1", "bl2"], key="pred_league")

    teams = load_data("""
        SELECT team_id, team_name
        FROM public.dim_team
        ORDER BY team_name
    """)

    if not teams.empty:
        home_team = st.selectbox("Home Team", teams["team_name"], key="pred_home")
        away_options = teams[teams["team_name"] != home_team]["team_name"].tolist()
        away_team = st.selectbox("Away Team", away_options, key="pred_away")

        if st.button("Predict Match"):
            home_id = int(teams.loc[teams.team_name == home_team, "team_id"].iloc[0])
            away_id = int(teams.loc[teams.team_name == away_team, "team_id"].iloc[0])

            ratings = load_data("""
                SELECT team_id, AVG(rating_after) AS elo
                FROM public.elo_rating
                WHERE team_id IN (:home_id, :away_id)
                GROUP BY team_id
            """) if False else None

            with engine.connect() as conn:
                ratings = pd.read_sql(text("""
                    SELECT team_id, AVG(rating_after) AS elo
                    FROM public.elo_rating
                    WHERE team_id IN (:home_id, :away_id)
                    GROUP BY team_id
                """), conn, params={"home_id": home_id, "away_id": away_id})

                goal_rates = pd.read_sql(text("""
                    SELECT AVG(home_goals_ft) AS avg_home,
                           AVG(away_goals_ft) AS avg_away
                    FROM public.fact_match
                    WHERE league_shortcut = :league
                      AND is_finished = TRUE
                      AND home_goals_ft IS NOT NULL
                      AND away_goals_ft IS NOT NULL
                """), conn, params={"league": league})

            rating_map = dict(zip(ratings["team_id"], ratings["elo"]))
            home_elo = float(rating_map.get(home_id, 1500))
            away_elo = float(rating_map.get(away_id, 1500))

            base_home = float(goal_rates.iloc[0]["avg_home"])
            base_away = float(goal_rates.iloc[0]["avg_away"])

            if not math.isfinite(base_home) or not math.isfinite(base_away):
                st.error("Historical goal averages are unavailable.")
            else:
                strength = 10 ** ((home_elo + 50 - away_elo) / 800)
                strength = max(0.65, min(strength, 1.50))

                expected_home = max(0.2, base_home * strength)
                expected_away = max(0.2, base_away / strength)

                def poisson_probability(goals, mean):
                    return math.exp(-mean) * mean**goals / math.factorial(goals)

                score_matrix = {}
                for h in range(9):
                    for a in range(9):
                        score_matrix[(h, a)] = (
                            poisson_probability(h, expected_home)
                            * poisson_probability(a, expected_away)
                        )

                total = sum(score_matrix.values())
                score_matrix = {k: v / total for k, v in score_matrix.items()}

                home_win = sum(v for (h, a), v in score_matrix.items() if h > a)
                draw = sum(v for (h, a), v in score_matrix.items() if h == a)
                away_win = sum(v for (h, a), v in score_matrix.items() if h < a)

                best_score = max(score_matrix, key=score_matrix.get)

                st.subheader(f"{home_team} vs {away_team}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Home Win", f"{home_win*100:.2f}%")
                c2.metric("Draw", f"{draw*100:.2f}%")
                c3.metric("Away Win", f"{away_win*100:.2f}%")

                st.write(f"**Expected goals:** {expected_home:.2f} – {expected_away:.2f}")
                st.success(
                    f"Most likely score: {home_team} {best_score[0]} – "
                    f"{best_score[1]} {away_team}"
                )

                outcome_df = pd.DataFrame({
                    "Outcome": ["Home Win", "Draw", "Away Win"],
                    "Probability (%)": [
                        home_win*100, draw*100, away_win*100
                    ]
                })
                st.plotly_chart(
                    px.bar(outcome_df, x="Outcome", y="Probability (%)",
                           title="Match Outcome Probabilities"),
                    use_container_width=True
                )

                score_df = pd.DataFrame([
                    {"Score": f"{h}-{a}", "Probability": p*100}
                    for (h, a), p in score_matrix.items()
                ]).sort_values("Probability", ascending=False).head(10)

                st.subheader("Most Likely Scorelines")
                st.dataframe(score_df, use_container_width=True)

# 4. TITLE RACE
elif page == "Title Race":
    st.header("Championship Simulation")

    df = load_data("""
        SELECT t.team_name, s.championship_probability, s.simulations
        FROM public.sim_results s
        JOIN public.dim_team t ON s.team_id = t.team_id
        ORDER BY s.championship_probability DESC
    """)

    st.dataframe(df, use_container_width=True)

    if not df.empty:
        st.plotly_chart(
            px.bar(df, x="team_name",
                   y="championship_probability",
                   title="Title Winning Probability (%)"),
            use_container_width=True
        )

# 5. HOME ADVANTAGE LAB
elif page == "Home Advantage Lab":
    st.header("Home Advantage Analysis")

    df = load_data("""
        SELECT league_shortcut, season_start_year,
        COUNT(*) AS matches,
        AVG(CASE WHEN home_goals_ft > away_goals_ft
            THEN 1.0 ELSE 0.0 END)*100 AS home_win_percentage
        FROM public.fact_match
        WHERE is_finished = TRUE
        GROUP BY league_shortcut, season_start_year
        ORDER BY season_start_year
    """)

    st.dataframe(df, use_container_width=True)

    if not df.empty:
        st.plotly_chart(
            px.line(df, x="season_start_year",
                    y="home_win_percentage",
                    color="league_shortcut",
                    markers=True),
            use_container_width=True
        )

# 6. MODEL REPORT CARD
elif page == "Model Report Card":
    st.header("Elo Model Report Card")

    col1, col2, col3 = st.columns(3)
    col1.metric("Training Matches", "5,508")
    col2.metric("Testing Matches", "4,284")
    col3.metric("Best K Factor", "10")

    st.write("Training period: 2010–2018")
    st.write("Testing period: 2019–2025")
    st.write("Home Advantage: 50 Elo points")
    st.write("Test Brier Score: 0.6140")
    st.write("Baseline Brier Score: 0.6506")
    st.write("Test Accuracy: 48.09%")

# 7. DATA HEALTH
elif page == "Data Health":
    st.header("ETL and Data Quality")

    matches = load_data("""
        SELECT COUNT(*) AS total_matches,
        COUNT(DISTINCT match_id) AS unique_matches
        FROM public.fact_match
    """)

    logs = load_data("""
        SELECT *
        FROM public.etl_run_log
        ORDER BY run_id DESC
        LIMIT 20
    """)

    checks = load_data("""
        SELECT *
        FROM public.dq_results
        ORDER BY run_id DESC
        LIMIT 50
    """)

    col1, col2 = st.columns(2)
    col1.metric("Total Matches", int(matches.iloc[0]["total_matches"]))
    col2.metric("Unique Matches", int(matches.iloc[0]["unique_matches"]))

    st.subheader("Pipeline Logs")
    st.dataframe(logs, use_container_width=True)

    st.subheader("Quality Checks")
    st.dataframe(checks, use_container_width=True)
