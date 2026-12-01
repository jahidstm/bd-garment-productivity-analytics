# Export a small star schema for Power BI and print the numbers the report should show.
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(ROOT / "data" / "processed" / "garment_clean.csv", parse_dates=["date", "week_start"])

dim_team = df[["team_key", "department", "team"]].drop_duplicates().sort_values("team_key")

# one row for every calendar day, which Power BI needs for a date table
dates = pd.DataFrame({"date": pd.date_range(df.date.min(), df.date.max())})
split = (df.date.min() + (df.date.max() - df.date.min()) / 2).normalize()
dates["day_name"] = dates.date.dt.day_name()
dates["week_start"] = dates.date - pd.to_timedelta((dates.date.dt.day_of_week - 5) % 7, unit="D")
dates["month"] = dates.date.dt.strftime("%Y-%m")
dates["period_half"] = (dates.date > split).map({False: "First half", True: "Second half"})

fact = df[["row_id", "date", "team_key", "targeted_productivity", "actual_productivity", "productivity_gap",
           "target_met", "smv", "wip", "over_time", "incentive", "idle_time", "idle_men",
           "no_of_style_change", "no_of_workers", "ot_incentive_swapped", "target_corrected",
           "productivity_over_1"]].copy()
fact["incentive_group"] = (fact.incentive > 0).map({True: "Incentive paid", False: "No incentive"})
# same bands as the notebook; the number prefix keeps them in order on an axis
fact["ot_band"] = pd.cut(fact.over_time / fact.no_of_workers, [-1, 0, 60, 120, 180, 1000],
                         labels=["1) 0", "2) 1-60", "3) 61-120", "4) 121-180", "5) over 180"])

assert fact.team_key.isin(dim_team.team_key).all() and fact.date.isin(dates.date).all()
assert not dim_team.team_key.duplicated().any() and not fact.ot_band.isna().any()

for name, table in [("fact_production", fact), ("dim_team", dim_team), ("dim_date", dates)]:
    table.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    print(f"{name}.csv: {len(table)} rows, {table.shape[1]} columns")

# the DAX Team Rank uses share met + gap/100000; check it gives the same order as the SQL ranking
teams = df.groupby(["department", "team_key"]).agg(share=("target_met", "mean"), gap=("productivity_gap", "mean"))
score = teams.share + teams.gap / 100000
dax_rank = score.groupby(level=0).rank(method="min").droplevel(0).astype(int)
sql = pd.read_csv(ROOT / "data" / "processed" / "sql_03_team_rank.csv").set_index("team_key")
assert (dax_rank.sort_index() == sql.worst_rank.sort_index()).all()
print("rank formula matches sql_03 for all teams")

print("\nexpected values")
for label, g in [("all", df), *df.groupby("department")]:
    met = g[g.target_met == 1]
    print(f"{label}: team days={len(g)} missed={int((g.target_met == 0).sum())} "
          f"%met={100 * g.target_met.mean():.1f} gap={g.productivity_gap.mean():.4f} "
          f"shortfall/day={g.productivity_gap.clip(upper=0).mean():.4f} "
          f"near-target share of met={100 * (met.productivity_gap < 0.005).mean():.1f} "
          f"OT/worker={(g.over_time / g.no_of_workers).mean():.1f} idle={g.idle_time.sum():.1f} "
          f"idle days={int((g.idle_time > 0).sum())}")
print("split date:", split.date())
