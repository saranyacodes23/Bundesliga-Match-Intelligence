-- ============================================================
-- BUNDESLIGA MATCH INTELLIGENCE
-- 18 SQL ANALYSIS QUERIES
-- Seasons: 2010/11 to 2025/26
-- Database: PostgreSQL
-- ============================================================

-- 1. Rebuild final league table and identify champions
WITH team_matches AS (
    SELECT
        league_shortcut,
        season_start_year,
        home_team_id AS team_id,
        home_goals_ft AS goals_for,
        away_goals_ft AS goals_against,
        CASE
            WHEN home_goals_ft > away_goals_ft THEN 3
            WHEN home_goals_ft = away_goals_ft THEN 1
            ELSE 0
        END AS points
    FROM public.fact_match
    WHERE is_finished = TRUE

    UNION ALL

    SELECT
        league_shortcut,
        season_start_year,
        away_team_id AS team_id,
        away_goals_ft AS goals_for,
        home_goals_ft AS goals_against,
        CASE
            WHEN away_goals_ft > home_goals_ft THEN 3
            WHEN away_goals_ft = home_goals_ft THEN 1
            ELSE 0
        END AS points
    FROM public.fact_match
    WHERE is_finished = TRUE
),
league_table AS (
    SELECT
        league_shortcut,
        season_start_year,
        team_id,
        COUNT(*) AS played,
        SUM(points) AS total_points,
        SUM(goals_for) AS goals_scored,
        SUM(goals_against) AS goals_conceded,
        SUM(goals_for) - SUM(goals_against) AS goal_difference
    FROM team_matches
    GROUP BY league_shortcut, season_start_year, team_id
),
ranked_table AS (
    SELECT
        l.*,
        t.team_name,
        RANK() OVER (
            PARTITION BY l.league_shortcut, l.season_start_year
            ORDER BY l.total_points DESC,
                     l.goal_difference DESC,
                     l.goals_scored DESC
        ) AS league_rank
    FROM league_table l
    JOIN public.dim_team t ON t.team_id = l.team_id
)
SELECT *,
       CASE WHEN league_rank = 1 THEN 'CHAMPION'
            ELSE NULL
       END AS champion_status
FROM ranked_table
ORDER BY league_shortcut, season_start_year, league_rank;


-- 2. Home win, draw and away win percentages per season
SELECT
    league_shortcut,
    season_start_year,
    COUNT(*) AS total_matches,
    ROUND(100.0 * AVG(
        CASE WHEN home_goals_ft > away_goals_ft THEN 1.0 ELSE 0.0 END
    ), 2) AS home_win_percentage,
    ROUND(100.0 * AVG(
        CASE WHEN home_goals_ft = away_goals_ft THEN 1.0 ELSE 0.0 END
    ), 2) AS draw_percentage,
    ROUND(100.0 * AVG(
        CASE WHEN home_goals_ft < away_goals_ft THEN 1.0 ELSE 0.0 END
    ), 2) AS away_win_percentage
FROM public.fact_match
WHERE is_finished = TRUE
GROUP BY league_shortcut, season_start_year
ORDER BY season_start_year, league_shortcut;


-- 3. Compare home win rate during 2020/21 with seasons before and after
SELECT
    league_shortcut,
    season_start_year,
    CASE
        WHEN season_start_year = 2020
             AND (attendance = 0 OR attendance IS NULL)
            THEN '2020/21 - No or unknown attendance'
        WHEN season_start_year = 2020
            THEN '2020/21 - Recorded attendance'
        WHEN season_start_year = 2019
            THEN '2019/20 - Before'
        WHEN season_start_year = 2021
            THEN '2021/22 - After'
    END AS attendance_period,
    COUNT(*) AS total_matches,
    ROUND(100.0 * AVG(
        CASE WHEN home_goals_ft > away_goals_ft
             THEN 1.0 ELSE 0.0 END
    ), 2) AS home_win_percentage
FROM public.fact_match
WHERE is_finished = TRUE
  AND season_start_year BETWEEN 2019 AND 2021
GROUP BY
    league_shortcut,
    season_start_year,
    CASE
        WHEN season_start_year = 2020
             AND (attendance = 0 OR attendance IS NULL)
            THEN '2020/21 - No or unknown attendance'
        WHEN season_start_year = 2020
            THEN '2020/21 - Recorded attendance'
        WHEN season_start_year = 2019
            THEN '2019/20 - Before'
        WHEN season_start_year = 2021
            THEN '2021/22 - After'
    END
ORDER BY league_shortcut, season_start_year, attendance_period;


-- 4. Goals by 15-minute interval
SELECT
    CASE
        WHEN minute BETWEEN 1 AND 15 THEN '01-15'
        WHEN minute BETWEEN 16 AND 30 THEN '16-30'
        WHEN minute BETWEEN 31 AND 45 THEN '31-45'
        WHEN minute BETWEEN 46 AND 60 THEN '46-60'
        WHEN minute BETWEEN 61 AND 75 THEN '61-75'
        WHEN minute BETWEEN 76 AND 90 THEN '76-90'
        WHEN minute > 90 THEN '90+'
        ELSE 'Unknown'
    END AS time_interval,
    COUNT(*) AS total_goals
FROM public.fact_goal
GROUP BY 1
ORDER BY MIN(minute) NULLS LAST;



-- 5. Half-time comebacks and probability of winning when leading

SELECT
    COUNT(*) AS matches_with_halftime_leader,

    SUM(CASE
        WHEN (home_goals_ht < away_goals_ht
              AND home_goals_ft > away_goals_ft)
          OR (away_goals_ht < home_goals_ht
              AND away_goals_ft > home_goals_ft)
        THEN 1 ELSE 0
    END) AS comeback_wins,

    SUM(CASE
        WHEN (home_goals_ht > away_goals_ht
              AND home_goals_ft > away_goals_ft)
          OR (away_goals_ht > home_goals_ht
              AND away_goals_ft > home_goals_ft)
        THEN 1 ELSE 0
    END) AS halftime_leaders_who_won,

    ROUND(100.0 * AVG(CASE
        WHEN (home_goals_ht > away_goals_ht
              AND home_goals_ft > away_goals_ft)
          OR (away_goals_ht > home_goals_ht
              AND away_goals_ft > home_goals_ft)
        THEN 1.0 ELSE 0.0
    END), 2) AS win_percentage

FROM public.fact_match
WHERE is_finished = TRUE
  AND home_goals_ht IS NOT NULL
  AND away_goals_ht IS NOT NULL
  AND home_goals_ft IS NOT NULL
  AND away_goals_ft IS NOT NULL
  AND home_goals_ht <> away_goals_ht;


-- 6. Biggest half-time comebacks
SELECT match_id, league_shortcut, season_start_year,
       home_goals_ht, away_goals_ht,
       home_goals_ft, away_goals_ft,
       CASE
           WHEN home_goals_ht < away_goals_ht
            AND home_goals_ft > away_goals_ft THEN 'Home comeback win'
           WHEN away_goals_ht < home_goals_ht
            AND away_goals_ft > home_goals_ft THEN 'Away comeback win'
       END AS comeback_type
FROM public.fact_match
WHERE is_finished = TRUE
  AND home_goals_ht IS NOT NULL
  AND away_goals_ht IS NOT NULL
  AND (
      (home_goals_ht <= away_goals_ht - 2 AND home_goals_ft > away_goals_ft)
      OR
      (away_goals_ht <= home_goals_ht - 2 AND away_goals_ft > home_goals_ft)
  )
ORDER BY ABS(home_goals_ft - away_goals_ft) DESC, match_id
LIMIT 50;




-- 7. Late drama: goals after minute 85 that changed match result

WITH goal_changes AS (
    SELECT
        g.match_id,
        g.minute,
        g.score_home_after,
        g.score_away_after,
        LAG(g.score_home_after, 1, 0) OVER (
            PARTITION BY g.match_id ORDER BY g.goal_id
        ) AS home_before,
        LAG(g.score_away_after, 1, 0) OVER (
            PARTITION BY g.match_id ORDER BY g.goal_id
        ) AS away_before
    FROM public.fact_goal g
)
SELECT
    m.match_id,
    m.league_shortcut,
    m.season_start_year,
    gc.minute,
    gc.home_before,
    gc.away_before,
    gc.score_home_after,
    gc.score_away_after,
    CASE
        WHEN gc.home_before <= gc.away_before
         AND gc.score_home_after > gc.score_away_after
            THEN 'Home takes the lead'
        WHEN gc.away_before <= gc.home_before
         AND gc.score_away_after > gc.score_home_after
            THEN 'Away takes the lead'
        WHEN gc.home_before > gc.away_before
         AND gc.score_home_after = gc.score_away_after
            THEN 'Away equalises'
        WHEN gc.away_before > gc.home_before
         AND gc.score_away_after = gc.score_home_after
            THEN 'Home equalises'
    END AS result_change
FROM goal_changes gc
JOIN public.fact_match m ON m.match_id = gc.match_id
WHERE gc.minute > 85
  AND m.is_finished = TRUE
  AND (
      (gc.home_before <= gc.away_before
       AND gc.score_home_after > gc.score_away_after)
      OR
      (gc.away_before <= gc.home_before
       AND gc.score_away_after > gc.score_home_after)
      OR
      (gc.home_before > gc.away_before
       AND gc.score_home_after = gc.score_away_after)
      OR
      (gc.away_before > gc.home_before
       AND gc.score_away_after = gc.score_home_after)
  )
ORDER BY m.season_start_year, gc.minute;




-- 8. Top 10 goal scorers per season and penalty share

WITH scorer_stats AS (
    SELECT
        m.league_shortcut,
        m.season_start_year,
        g.scorer_name,
        COUNT(*) AS total_goals,
        SUM(CASE WHEN g.is_penalty = TRUE THEN 1 ELSE 0 END)
            AS penalty_goals,
        ROUND(
            100.0 * SUM(CASE WHEN g.is_penalty = TRUE THEN 1 ELSE 0 END)
            / NULLIF(COUNT(*), 0), 2
        ) AS penalty_percentage
    FROM public.fact_goal g
    JOIN public.fact_match m
        ON g.match_id = m.match_id
    WHERE g.scorer_name IS NOT NULL
      AND COALESCE(g.is_own_goal, FALSE) = FALSE
    GROUP BY
        m.league_shortcut,
        m.season_start_year,
        g.scorer_name
),
ranked_scorers AS (
    SELECT *,
        RANK() OVER (
            PARTITION BY league_shortcut, season_start_year
            ORDER BY total_goals DESC
        ) AS scorer_rank
    FROM scorer_stats
)
SELECT *
FROM ranked_scorers
WHERE scorer_rank <= 10
ORDER BY league_shortcut, season_start_year, scorer_rank;



-- 9. Average attendance per stadium and attendance-home points correlation

SELECT
    'Average attendance per stadium' AS analysis_type,
    v.stadium,
    COUNT(*) AS total_matches,
    ROUND(AVG(m.attendance)::numeric, 0) AS average_attendance,
    NULL::numeric AS attendance_home_points_correlation
FROM public.fact_match m
JOIN public.dim_venue v
    ON m.venue_id = v.venue_id
WHERE m.is_finished = TRUE
  AND m.attendance IS NOT NULL
GROUP BY v.stadium

UNION ALL

SELECT
    'Attendance and home-points correlation',
    'All stadiums',
    COUNT(*),
    NULL::numeric,
    ROUND(CORR(
        m.attendance::double precision,
        CASE
            WHEN m.home_goals_ft > m.away_goals_ft THEN 3
            WHEN m.home_goals_ft = m.away_goals_ft THEN 1
            ELSE 0
        END::double precision
    )::numeric, 3)
FROM public.fact_match m
WHERE m.is_finished = TRUE
  AND m.attendance IS NOT NULL
  AND m.home_goals_ft IS NOT NULL
  AND m.away_goals_ft IS NOT NULL

ORDER BY analysis_type, stadium;


-- 10. Matchday with the most goals
SELECT league_shortcut, season_start_year, matchday,
       COUNT(*) AS matches,
       SUM(home_goals_ft + away_goals_ft) AS total_goals,
       ROUND(AVG(home_goals_ft + away_goals_ft), 2) AS average_goals
FROM public.fact_match
WHERE is_finished = TRUE
  AND matchday IS NOT NULL
GROUP BY league_shortcut, season_start_year, matchday
ORDER BY total_goals DESC
LIMIT 20;



-- 11. Official league-table validation differences
SELECT
    v.league_shortcut,
    v.season_start_year,
    t.team_name,
    v.official_points,
    v.computed_points,
    v.points_diff
FROM public.table_validation v
LEFT JOIN public.dim_team t
    ON t.team_id = v.team_id
WHERE v.points_diff <> 0
ORDER BY ABS(v.points_diff) DESC, v.season_start_year;


-- 12. Match-goal records versus final score totals
WITH match_totals AS (
    SELECT match_id,
           home_goals_ft + away_goals_ft AS recorded_score_goals
    FROM public.fact_match
    WHERE is_finished = TRUE
      AND home_goals_ft IS NOT NULL
      AND away_goals_ft IS NOT NULL
),
goal_totals AS (
    SELECT match_id, COUNT(*) AS stored_goal_records
    FROM public.fact_goal
    GROUP BY match_id
)
SELECT
    COUNT(*) AS evaluated_matches,
    SUM(CASE
        WHEN COALESCE(g.stored_goal_records, 0) <> m.recorded_score_goals
        THEN 1 ELSE 0 END) AS mismatched_matches,
    ROUND(100.0 * SUM(CASE
        WHEN COALESCE(g.stored_goal_records, 0) <> m.recorded_score_goals
        THEN 1.0 ELSE 0.0 END) / NULLIF(COUNT(*), 0), 2)
        AS mismatch_percentage
FROM match_totals m
LEFT JOIN goal_totals g ON g.match_id = m.match_id;


-- 13. Longest unbeaten streak by team
WITH team_results AS (
    SELECT match_id, kickoff_utc, home_team_id AS team_id,
           CASE WHEN home_goals_ft >= away_goals_ft THEN 1 ELSE 0 END AS unbeaten
    FROM public.fact_match
    WHERE is_finished = TRUE
      AND home_goals_ft IS NOT NULL
      AND away_goals_ft IS NOT NULL

    UNION ALL

    SELECT match_id, kickoff_utc, away_team_id AS team_id,
           CASE WHEN away_goals_ft >= home_goals_ft THEN 1 ELSE 0 END AS unbeaten
    FROM public.fact_match
    WHERE is_finished = TRUE
      AND home_goals_ft IS NOT NULL
      AND away_goals_ft IS NOT NULL
),
streak_groups AS (
    SELECT *,
           SUM(CASE WHEN unbeaten = 0 THEN 1 ELSE 0 END)
           OVER (PARTITION BY team_id ORDER BY kickoff_utc, match_id)
           AS streak_group
    FROM team_results
),
streaks AS (
    SELECT team_id, streak_group,
           COUNT(*) AS unbeaten_matches,
           MIN(kickoff_utc) AS streak_start,
           MAX(kickoff_utc) AS streak_end
    FROM streak_groups
    WHERE unbeaten = 1
    GROUP BY team_id, streak_group
)
SELECT t.team_name, s.unbeaten_matches,
       s.streak_start, s.streak_end
FROM streaks s
JOIN public.dim_team t ON t.team_id = s.team_id
ORDER BY s.unbeaten_matches DESC
LIMIT 20;


-- 14. Team rolling points over the last five matches
WITH team_matches AS (
    SELECT match_id, kickoff_utc, home_team_id AS team_id,
           CASE
               WHEN home_goals_ft > away_goals_ft THEN 3
               WHEN home_goals_ft = away_goals_ft THEN 1
               ELSE 0
           END AS points
    FROM public.fact_match
    WHERE is_finished = TRUE

    UNION ALL

    SELECT match_id, kickoff_utc, away_team_id AS team_id,
           CASE
               WHEN away_goals_ft > home_goals_ft THEN 3
               WHEN away_goals_ft = home_goals_ft THEN 1
               ELSE 0
           END AS points
    FROM public.fact_match
    WHERE is_finished = TRUE
),
rolling AS (
    SELECT *,
           SUM(points) OVER (
               PARTITION BY team_id
               ORDER BY kickoff_utc, match_id
               ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
           ) AS last_five_points,
           COUNT(*) OVER (
               PARTITION BY team_id
               ORDER BY kickoff_utc, match_id
               ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
           ) AS matches_in_window
    FROM team_matches
)
SELECT t.team_name, r.kickoff_utc,
       r.matches_in_window, r.last_five_points
FROM rolling r
JOIN public.dim_team t ON t.team_id = r.team_id
WHERE r.matches_in_window = 5
ORDER BY r.kickoff_utc DESC, t.team_name;




-- 15. Promoted teams: first BL1 season points vs pre-promotion Elo

WITH bl2_teams AS (
    SELECT DISTINCT
        home_team_id AS team_id,
        season_start_year
    FROM public.fact_match
    WHERE league_shortcut = 'bl2'

    UNION

    SELECT DISTINCT
        away_team_id AS team_id,
        season_start_year
    FROM public.fact_match
    WHERE league_shortcut = 'bl2'
),
bl1_teams AS (
    SELECT DISTINCT
        home_team_id AS team_id,
        season_start_year
    FROM public.fact_match
    WHERE league_shortcut = 'bl1'

    UNION

    SELECT DISTINCT
        away_team_id AS team_id,
        season_start_year
    FROM public.fact_match
    WHERE league_shortcut = 'bl1'
),
promoted AS (
    SELECT
        b2.team_id,
        b2.season_start_year AS bl2_season,
        b1.season_start_year AS first_bl1_season
    FROM bl2_teams b2
    JOIN bl1_teams b1
        ON b1.team_id = b2.team_id
       AND b1.season_start_year = b2.season_start_year + 1
),
first_bl1_points AS (
    SELECT
        p.team_id,
        p.bl2_season,
        p.first_bl1_season,
        SUM(
            CASE
                WHEN m.home_team_id = p.team_id
                     AND m.home_goals_ft > m.away_goals_ft THEN 3
                WHEN m.away_team_id = p.team_id
                     AND m.away_goals_ft > m.home_goals_ft THEN 3
                WHEN m.home_goals_ft = m.away_goals_ft THEN 1
                ELSE 0
            END
        ) AS first_bl1_points
    FROM promoted p
    JOIN public.fact_match m
        ON m.league_shortcut = 'bl1'
       AND m.season_start_year = p.first_bl1_season
       AND (m.home_team_id = p.team_id OR m.away_team_id = p.team_id)
       AND m.is_finished = TRUE
    GROUP BY p.team_id, p.bl2_season, p.first_bl1_season
),
pre_promotion_elo AS (
    SELECT DISTINCT ON (p.team_id, p.bl2_season)
        p.team_id,
        p.bl2_season,
        e.rating_after AS elo_before_promotion
    FROM promoted p
    JOIN public.elo_rating e
        ON e.team_id = p.team_id
    JOIN public.fact_match m
        ON m.match_id = e.match_id
       AND m.league_shortcut = 'bl2'
       AND m.season_start_year = p.bl2_season
    ORDER BY p.team_id, p.bl2_season, m.kickoff_utc DESC
)
SELECT
    t.team_name,
    f.bl2_season,
    f.first_bl1_season,
    f.first_bl1_points,
    ROUND(e.elo_before_promotion::numeric, 2) AS elo_before_promotion
FROM first_bl1_points f
LEFT JOIN pre_promotion_elo e
    ON e.team_id = f.team_id
   AND e.bl2_season = f.bl2_season
JOIN public.dim_team t
    ON t.team_id = f.team_id
ORDER BY f.first_bl1_season, f.first_bl1_points DESC;
\n\n
-- 16. Top 10 highest Elo ratings ever reached with date
SELECT
    t.team_name,
    m.kickoff_utc AS rating_date,
    e.rating_after AS elo_rating
FROM public.elo_rating e
JOIN public.dim_team t
    ON t.team_id = e.team_id
JOIN public.fact_match m
    ON m.match_id = e.match_id
ORDER BY e.rating_after DESC
LIMIT 10;



-- 17. Elo favourite win percentage during test seasons

WITH match_elo AS (
    SELECT
        m.match_id,
        m.league_shortcut,
        m.season_start_year,
        m.home_goals_ft,
        m.away_goals_ft,
        eh.rating_before AS home_elo,
        ea.rating_before AS away_elo
    FROM public.fact_match m
    JOIN public.elo_rating eh
        ON eh.match_id = m.match_id
       AND eh.team_id = m.home_team_id
    JOIN public.elo_rating ea
        ON ea.match_id = m.match_id
       AND ea.team_id = m.away_team_id
    WHERE m.is_finished = TRUE
      AND m.season_start_year BETWEEN 2019 AND 2025
      AND m.home_goals_ft IS NOT NULL
      AND m.away_goals_ft IS NOT NULL
),
favourites AS (
    SELECT *,
        CASE
            WHEN home_elo > away_elo THEN 'home'
            WHEN away_elo > home_elo THEN 'away'
            ELSE 'equal'
        END AS favourite
    FROM match_elo
)
SELECT
    league_shortcut,
    season_start_year,
    COUNT(*) FILTER (WHERE favourite <> 'equal') AS evaluated_matches,
    COUNT(*) FILTER (
        WHERE (favourite = 'home' AND home_goals_ft > away_goals_ft)
           OR (favourite = 'away' AND away_goals_ft > home_goals_ft)
    ) AS favourite_wins,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE (favourite = 'home' AND home_goals_ft > away_goals_ft)
               OR (favourite = 'away' AND away_goals_ft > home_goals_ft)
        )
        / NULLIF(COUNT(*) FILTER (WHERE favourite <> 'equal'), 0),
        2
    ) AS favourite_win_percentage
FROM favourites
GROUP BY league_shortcut, season_start_year
ORDER BY season_start_year, league_shortcut;


-- 18. Data completeness: missing goal minutes and scorer names
SELECT
    COUNT(*) AS total_goal_records,
    SUM(CASE WHEN minute IS NULL THEN 1 ELSE 0 END) AS missing_minutes,
    SUM(CASE WHEN scorer_name IS NULL THEN 1 ELSE 0 END) AS missing_scorer_names,
    ROUND(100.0 * SUM(CASE WHEN minute IS NULL THEN 1.0 ELSE 0.0 END)
          / NULLIF(COUNT(*), 0), 2) AS missing_minute_percentage
FROM public.fact_goal;
