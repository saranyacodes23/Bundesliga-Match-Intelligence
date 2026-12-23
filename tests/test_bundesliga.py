
import pandas as pd


def test_match_id_is_unique():
    df = pd.DataFrame({"match_id": [1, 2, 3]})
    assert df["match_id"].is_unique


def test_duplicate_match_id_detection():
    df = pd.DataFrame({"match_id": [1, 2, 2]})
    assert not df["match_id"].is_unique


def test_negative_scores_detection():
    df = pd.DataFrame({
        "home_goals": [2, 1, -1],
        "away_goals": [0, 3, 2]
    })
    assert (df[["home_goals", "away_goals"]] < 0).any().any()


def test_valid_scores():
    df = pd.DataFrame({
        "home_goals": [2, 1],
        "away_goals": [0, 3]
    })
    assert (df[["home_goals", "away_goals"]] >= 0).all().all()


def test_home_and_away_teams_differ():
    home_team = 10
    away_team = 20
    assert home_team != away_team


def test_goal_score_after_goal():
    score_home_after = 2
    score_away_after = 1
    assert score_home_after + score_away_after >= 1


def test_valid_elo_range():
    elo = 1600
    assert 1000 <= elo <= 2200


def test_invalid_elo_range():
    elo = 2500
    assert not (1000 <= elo <= 2200)


def test_championship_probabilities_sum_to_100():
    probabilities = [82.336667, 17.441667, 0.146667,
                     0.055, 0.02]
    assert abs(sum(probabilities) - 100) < 0.001


def test_points_calculation():
    home_goals = 2
    away_goals = 1

    points = 3 if home_goals > away_goals else (
        1 if home_goals == away_goals else 0
    )

    assert points == 3


from src.transform.transform_data import transform_matches, get_result


def test_get_result_by_type_id():
    match = {
        "matchResults": [
            {"resultTypeID": 1, "pointsTeam1": 1, "pointsTeam2": 0}
        ]
    }
    assert get_result(match, 1, "Halbzeit") == (1, 0)


def test_get_result_fallback_by_name():
    match = {
        "matchResults": [
            {"resultName": "Endergebnis", "pointsTeam1": 3, "pointsTeam2": 2}
        ]
    }
    assert get_result(match, 2, "Endergebnis") == (3, 2)


def test_transform_matches_extracts_correct_data():
    raw_data = {
        "bl1_2024": [{
            "matchID": 100,
            "matchResults": [
                {"resultTypeID": 1, "pointsTeam1": 1, "pointsTeam2": 0},
                {"resultTypeID": 2, "pointsTeam1": 2, "pointsTeam2": 1}
            ],
            "team1": {"teamId": 10, "teamName": "Bayern"},
            "team2": {"teamId": 20, "teamName": "Dortmund"},
            "group": {"groupOrderID": 5},
            "location": {"locationID": 30},
            "matchDateTimeUTC": "2024-09-01T15:30:00",
            "matchIsFinished": True,
            "numberOfViewers": 50000,
            "lastUpdateDateTime": "2024-09-01T18:00:00"
        }]
    }

    df = transform_matches(raw_data)

    assert len(df) == 1
    assert df.iloc[0]["match_id"] == 100
    assert df.iloc[0]["league_shortcut"] == "bl1"
    assert df.iloc[0]["season_start_year"] == 2024
    assert df.iloc[0]["home_goals_ft"] == 2
    assert df.iloc[0]["away_goals_ft"] == 1


def test_transform_matches_removes_duplicate_ids():
    raw_data = {
        "bl1_2024": [
            {"matchID": 100},
            {"matchID": 100}
        ]
    }

    df = transform_matches(raw_data)

    assert len(df) == 1
    assert df["match_id"].is_unique


def test_transform_matches_converts_dates_to_utc():
    raw_data = {
        "bl1_2024": [{
            "matchID": 101,
            "matchDateTimeUTC": "2024-09-01T15:30:00",
            "lastUpdateDateTime": "2024-09-01T18:00:00"
        }]
    }

    df = transform_matches(raw_data)

    assert str(df["kickoff_utc"].dtype) == "datetime64[ns, UTC]"
    assert str(df["last_update_utc"].dtype) == "datetime64[ns, UTC]"
