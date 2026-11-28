-- Question: is each team getting better or worse from one week to the next?
-- LAG takes the team's previous recorded week. Check prev_week_start and days_recorded
-- before reading much into a change (the first week has very few days).
WITH team_week AS (
    SELECT team_key,
           week_start,
           COUNT(*)                 AS days_recorded,
           AVG(actual_productivity) AS avg_actual
    FROM production
    GROUP BY team_key, week_start
),
with_previous AS (
    SELECT team_key,
           week_start,
           days_recorded,
           avg_actual,
           LAG(week_start) OVER (PARTITION BY team_key ORDER BY week_start) AS prev_week_start,
           LAG(avg_actual) OVER (PARTITION BY team_key ORDER BY week_start) AS prev_actual
    FROM team_week
)
SELECT team_key,
       week_start,
       prev_week_start,
       days_recorded,
       ROUND(avg_actual, 3)               AS avg_actual,
       ROUND(prev_actual, 3)              AS prev_actual,
       ROUND(avg_actual - prev_actual, 3) AS change
FROM with_previous
ORDER BY team_key, week_start;
