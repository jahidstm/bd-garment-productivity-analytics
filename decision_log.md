# Cleaning decision log

Raw file: `data/raw/garments_worker_productivity.csv` (1197 rows, 15 columns, 2015-01-01 to 2015-03-11).
Cleaned by `scripts/02_clean.py`. No rows were removed or added.
Counts come from `scripts/01_profile.py` and `scripts/02_clean.py`.

## Issues found

- `department` has three spellings: `sweing` (691), `finishing` (249), `finishing ` with a trailing space (257).
- `wip` is empty in 506 rows, which is every finishing row and no sewing row.
- `quarter` runs from Quarter1 to Quarter5 and matches the week of the month in all 1197 rows.
- On 2015-03-09, 10 finishing rows have `over_time` = 0 and a very large `incentive` (up to 3600).
  Finishing has no incentive on any other day.
- One row (sewing team 7, 2015-02-05) has a target of 0.07. The next lowest target is 0.35.
- `actual_productivity` is above 1 in 37 rows (maximum 1.1204).
- `no_of_workers` is fractional (for example 30.5) in 140 sewing rows.
- `idle_time` and `idle_men` are non-zero in only 18 rows, all sewing.
- `wip` has 22 IQR outliers (maximum 23122); `incentive` and `over_time` also have large values.
- There are no Friday rows. 2015-02-21 (a Saturday) is also missing.
- No full duplicate rows, and no duplicate (date, department, team).

## Decisions

| # | What | Why | Rows affected | Alternative considered |
|---|------|-----|---------------|------------------------|
| 1 | Trimmed spaces in `department` and renamed `sweing` to `sewing` | Same department written differently | 257 trimmed, 691 renamed | Keep original spelling |
| 2 | Renamed `quarter` to `week_of_month` (1 to 5) | The values are weeks of the month, not quarters of a year | 1197 | Drop the column |
| 3 | Swapped `over_time` and `incentive` back for finishing rows on 2015-03-09; flag `ot_incentive_swapped` | The `incentive` values equal workers x 120 or more, which looks like overtime minutes; `over_time` is 0. This is an inference, not confirmed by the source | 10 | Set both to empty; keep as recorded |
| 4 | Changed target 0.07 to 0.70; flag `target_corrected` | Looks like a typing error. This changes the row from "target met" to "missed". Not confirmed by the source | 1 | Keep 0.07; drop the row |
| 5 | Left `wip` empty | Empty for all finishing rows, so work in progress seems not to be recorded there. Filling 0 would invent data | 506 | Fill with 0 or the median |
| 6 | Kept productivity above 1; flag `productivity_over_1` | A team can beat the standard output | 37 | Cap at 1 |
| 7 | Kept fractional `no_of_workers` | Possibly workers shared between teams (assumption) | 140 | Round |
| 8 | Kept all outliers in `wip`, `over_time`, `incentive`, `idle_time` | No evidence they are wrong. Averages can be affected, so check medians too | 0 changed | Remove or cap |
| 9 | Added `team_key` (for example SEW-07, FIN-07) | Team numbers 1 to 12 repeat across departments and may not be the same people | 1197 | Use `team` alone |
| 10 | Added `target_met` (actual >= target) and `productivity_gap` (actual - target) | Needed for the business question | 1197 | Count a near miss as met |
| 11 | Added `week_start` with weeks starting on Saturday | No Friday rows, so Friday looks like the weekly holiday | 1197 | ISO weeks (Monday start) |

## Limits to remember

- The data covers 10 weeks, not a full quarter. The first week (starting 2014-12-27) has only 19 rows.
- Idle time is recorded in only 18 rows, so an idle time Pareto is a small sample. The values fall into two
  ranges (2 to 8 and 90 to 300), which may be different units. They were not converted.
- Finishing teams have no incentive recorded (after decision 3), and no style changes,
  so incentive and style change analysis applies to sewing only.
- A team does not have a row for every date. A "streak" means consecutive recorded days.
