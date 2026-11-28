-- Question: what is the longest run of missed targets for each team?
-- "Consecutive" means consecutive recorded days for that team.
-- Gaps and islands: the difference of the two row numbers stays the same inside one run.
WITH numbered AS (
    SELECT team_key,
           date,
           target_met,
           ROW_NUMBER() OVER (PARTITION BY team_key ORDER BY date)
         - ROW_NUMBER() OVER (PARTITION BY team_key, target_met ORDER BY date) AS run_id
    FROM production
),
missed_runs AS (
    SELECT team_key,
           COUNT(*)  AS streak_days,
           MIN(date) AS streak_start,
           MAX(date) AS streak_end
    FROM numbered
    WHERE target_met = 0
    GROUP BY team_key, run_id
),
ordered AS (
    SELECT team_key,
           streak_days,
           streak_start,
           streak_end,
           ROW_NUMBER() OVER (PARTITION BY team_key ORDER BY streak_days DESC, streak_start) AS pick
    FROM missed_runs
)
SELECT team_key, streak_days, streak_start, streak_end
FROM ordered
WHERE pick = 1
ORDER BY streak_days DESC, team_key;
