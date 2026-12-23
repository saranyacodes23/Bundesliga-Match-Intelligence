
import pandas as pd


def get_result(match, result_type_id, result_name):
    results = match.get("matchResults", [])

    for result in results:
        if result.get("resultTypeID") == result_type_id:
            return result.get("pointsTeam1"), result.get("pointsTeam2")

    for result in results:
        if result.get("resultName") == result_name:
            return result.get("pointsTeam1"), result.get("pointsTeam2")

    return None, None


def transform_matches(raw_data):

    rows = []

    for season_file, matches in raw_data.items():

        league = season_file.split("_")[0]
        season = int(season_file.split("_")[1])

        for match in matches:

            ht_home, ht_away = get_result(match, 1, "Halbzeit")
            ft_home, ft_away = get_result(match, 2, "Endergebnis")

            team1 = match.get("team1") or {}
            team2 = match.get("team2") or {}
            group = match.get("group") or {}
            location = match.get("location") or {}

            rows.append({
                "match_id": match.get("matchID"),
                "league_shortcut": league,
                "season_start_year": season,
                "matchday": group.get("groupOrderID"),
                "kickoff_utc": match.get("matchDateTimeUTC"),
                "home_team_id": team1.get("teamId"),
                "away_team_id": team2.get("teamId"),
                "home_team_name": team1.get("teamName"),
                "away_team_name": team2.get("teamName"),
                "home_goals_ht": ht_home,
                "away_goals_ht": ht_away,
                "home_goals_ft": ft_home,
                "away_goals_ft": ft_away,
                "is_finished": match.get("matchIsFinished"),
                "attendance": match.get("numberOfViewers"),
                "venue_id": location.get("locationID"),
                "last_update_utc": match.get("lastUpdateDateTime")
            })

    df = pd.DataFrame(rows).drop_duplicates(subset=["match_id"])

    df["kickoff_utc"] = pd.to_datetime(
        df["kickoff_utc"], utc=True, errors="coerce"
    )

    df["last_update_utc"] = pd.to_datetime(
        df["last_update_utc"], utc=True, errors="coerce"
    )

    return df
