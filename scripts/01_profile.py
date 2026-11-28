# Profile the raw file. Prints facts only, changes nothing.
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "garments_worker_productivity.csv"
df = pd.read_csv(RAW)
df["date_parsed"] = pd.to_datetime(df["date"], format="%m/%d/%Y")


def section(title):
    print(f"\n=== {title} ===")


section("shape and types")
print(df.shape)
print(df.dtypes)

section("nulls per column")
print(df.isna().sum())

section("category values (quotes show stray spaces)")
for col in ["quarter", "department", "day", "team"]:
    print(col, {repr(k): int(v) for k, v in df[col].value_counts().sort_index().items()})

section("dates")
print(df["date_parsed"].min().date(), "to", df["date_parsed"].max().date())
print("distinct dates:", df["date_parsed"].nunique())
print("rows per weekday:", df["date_parsed"].dt.day_name().value_counts().to_dict())
print("day column mismatches with date:", int((df["day"] != df["date_parsed"].dt.day_name()).sum()))
span = df.groupby("quarter")["date_parsed"].agg(["min", "max", "count"])
print(span)

section("duplicates")
print("full duplicate rows:", int(df.duplicated().sum()))
key = [df["date"], df["department"].str.strip(), df["team"]]
print("duplicate (date, department, team):", int(pd.concat(key, axis=1).duplicated().sum()))

section("numeric summary")
print(df.describe().T.to_string())

section("wip nulls by department")
print(df.groupby(df["department"].str.strip())["wip"].apply(lambda s: f"{s.isna().sum()} of {len(s)}"))

section("productivity above 1")
for col in ["actual_productivity", "targeted_productivity"]:
    print(col, "> 1:", int((df[col] > 1).sum()), "max:", df[col].max())
print(df.loc[df["actual_productivity"] > 1].groupby(df["department"].str.strip()).size())

section("targets")
print(df["targeted_productivity"].value_counts().sort_index())
print("rows meeting target:", int((df["actual_productivity"] >= df["targeted_productivity"]).sum()))

section("fractional number of workers")
frac = df["no_of_workers"] % 1 != 0
print("rows:", int(frac.sum()))
print(df.loc[frac].groupby(df["department"].str.strip()).size())

section("zero-heavy columns")
for col in ["incentive", "idle_time", "idle_men", "over_time", "no_of_style_change"]:
    print(f"{col}: {int((df[col] == 0).sum())} zeros of {len(df)}")
print("rows with idle_time > 0:", int((df["idle_time"] > 0).sum()))
print(df.loc[df["idle_time"] > 0, ["date", "department", "team", "idle_time", "idle_men", "actual_productivity"]].to_string(index=False))

section("IQR outliers")
for col in ["idle_time", "idle_men", "over_time", "incentive", "wip", "smv"]:
    q1, q3 = df[col].quantile([0.25, 0.75])
    low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    out = ((df[col] < low) | (df[col] > high)).sum()
    print(f"{col}: {int(out)} outside [{low:.2f}, {high:.2f}], max {df[col].max()}")

section("largest values")
print(df.nlargest(8, "incentive")[["date", "department", "team", "incentive", "over_time", "no_of_workers", "actual_productivity"]].to_string(index=False))
print(df.nlargest(5, "wip")[["date", "department", "team", "wip"]].to_string(index=False))
print(df.nlargest(5, "over_time")[["date", "department", "team", "over_time", "no_of_workers"]].to_string(index=False))

section("rows per department and team")
print(df.groupby([df["department"].str.strip(), "team"]).size().unstack())

section("style change by department")
print(pd.crosstab(df["department"].str.strip(), df["no_of_style_change"]))
