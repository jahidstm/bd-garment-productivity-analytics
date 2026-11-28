-- Question: within each department, which teams miss target most often?
-- Rank 1 = worst. Ties on share of days met are broken by average gap.
WITH team_total AS (
    SELECT department,
           team_key,
           COUNT(*)                   AS days_recorded,
           COUNT(*) - SUM(target_met) AS days_missed,
           AVG(target_met)            AS share_met,
           AVG(productivity_gap)      AS avg_gap
    FROM production
    GROUP BY department, team_key
)
SELECT department,
       RANK() OVER (PARTITION BY department ORDER BY share_met, avg_gap) AS worst_rank,
       team_key,
       days_recorded,
       days_missed,
       ROUND(100 * share_met, 1) AS pct_days_met,
       ROUND(avg_gap, 3)         AS avg_gap
FROM team_total
ORDER BY department, worst_rank;
