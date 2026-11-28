-- Question: how did each team do against target in each week?
WITH team_week AS (
    SELECT department,
           team_key,
           week_start,
           COUNT(*)                   AS days_recorded,
           AVG(targeted_productivity) AS avg_target,
           AVG(actual_productivity)   AS avg_actual,
           AVG(productivity_gap)      AS avg_gap,
           AVG(target_met)            AS share_met,
           SUM(idle_time)             AS idle_time,
           SUM(over_time)             AS over_time
    FROM production
    GROUP BY department, team_key, week_start
)
SELECT department,
       team_key,
       week_start,
       days_recorded,
       ROUND(avg_target, 3)      AS avg_target,
       ROUND(avg_actual, 3)      AS avg_actual,
       ROUND(avg_gap, 3)         AS avg_gap,
       ROUND(100 * share_met, 1) AS pct_days_met,
       idle_time,
       over_time
FROM team_week
ORDER BY team_key, week_start;
