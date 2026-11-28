# Run the SQL files, save each result, and cross-check them against pandas.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/garment_db")

results = {}
for path in sorted((ROOT / "sql").glob("0[1-4]_*.sql")):
    with engine.connect() as conn:
        result = pd.read_sql(path.read_text(), conn)
    result.to_csv(ROOT / "data" / "processed" / f"sql_{path.stem}.csv", index=False)
    results[path.stem] = result
    print(path.name, "->", len(result), "rows")

# cross-check with pandas, without using the SQL logic
df = pd.read_csv(ROOT / "data" / "processed" / "garment_clean.csv").sort_values(["team_key", "date"])
by_team = df.groupby("team_key")["target_met"]

rank = results["03_team_rank"].set_index("team_key").sort_index()
assert (rank["days_missed"] == by_team.size() - by_team.sum()).all()
assert ((rank["pct_days_met"] - 100 * by_team.mean()).abs() <= 0.051).all()


def longest_miss(values):
    best = run = 0
    for met in values:
        run = 0 if met else run + 1
        best = max(best, run)
    return best


streaks = results["04_missed_target_streaks"].set_index("team_key")["streak_days"].sort_index()
expected = by_team.apply(longest_miss)
assert (streaks == expected[expected > 0]).all()

assert results["01_team_week_rollup"]["days_recorded"].sum() == len(df)
print("cross-check passed: days missed, % days met, longest streak, row total")
