# Clean the raw file: data/raw -> data/processed/garment_clean.csv
# Every rule here has a matching entry in decision_log.md.
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "raw" / "garments_worker_productivity.csv")
raw_rows = len(df)
df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")

# 1. department names
trailing = df["department"] != df["department"].str.strip()
df["department"] = df["department"].str.strip().replace({"sweing": "sewing"})
print("trailing spaces fixed:", trailing.sum())
print("sweing renamed:", (df["department"] == "sewing").sum())

# 2. 'quarter' is really the week of the month
week_of_month = (df["date"].dt.day - 1) // 7 + 1
assert (df["quarter"] == "Quarter" + week_of_month.astype(str)).all()
df["quarter"] = week_of_month
df = df.rename(columns={"quarter": "week_of_month"})

# 3. finishing rows where over_time and incentive were entered in each other's column
swapped = (df["department"] == "finishing") & (df["over_time"] == 0) & (df["incentive"] > 0)
df["ot_incentive_swapped"] = swapped.astype(int)
df.loc[swapped, ["over_time", "incentive"]] = df.loc[swapped, ["incentive", "over_time"]].to_numpy()
print("over_time/incentive swapped back:", swapped.sum())

# 4. target 0.07 treated as a typing error for 0.70
typo = df["targeted_productivity"] == 0.07
df["target_corrected"] = typo.astype(int)
df.loc[typo, "targeted_productivity"] = 0.70
print("target 0.07 corrected:", typo.sum())

# 5. wip is empty only for finishing, so it stays empty
assert (df["wip"].isna() == (df["department"] == "finishing")).all()
print("wip left empty (finishing):", df["wip"].isna().sum())

# 6. values kept but flagged
df["productivity_over_1"] = (df["actual_productivity"] > 1).astype(int)
print("productivity above 1 flagged:", df["productivity_over_1"].sum())

# 7. new columns
df["team_key"] = df["department"].str[:3].str.upper() + "-" + df["team"].astype(str).str.zfill(2)
df["target_met"] = (df["actual_productivity"] >= df["targeted_productivity"]).astype(int)
df["productivity_gap"] = (df["actual_productivity"] - df["targeted_productivity"]).round(6)
# working week starts on Saturday (no Friday rows in the data)
days_since_saturday = (df["date"].dt.day_of_week - 5) % 7
df["week_start"] = df["date"] - pd.to_timedelta(days_since_saturday, unit="D")

df = df.sort_values(["date", "department", "team"]).reset_index(drop=True)
df.insert(0, "row_id", range(1, len(df) + 1))

# checks
assert len(df) == raw_rows
assert not df.duplicated(["date", "team_key"]).any()
assert set(df["department"]) == {"sewing", "finishing"}
assert not df.drop(columns="wip").isna().any().any()
assert df["targeted_productivity"].between(0.3, 1).all()

out = ROOT / "data" / "processed" / "garment_clean.csv"
df.to_csv(out, index=False, date_format="%Y-%m-%d")
print("saved", len(df), "rows,", df.shape[1], "columns to", out.name)
print("target met:", df["target_met"].sum(), "missed:", (1 - df["target_met"]).sum())
print("teams:", df["team_key"].nunique(), "weeks:", df["week_start"].nunique())
print("rows per week:", {str(k.date()): int(v) for k, v in df["week_start"].value_counts().sort_index().items()})
