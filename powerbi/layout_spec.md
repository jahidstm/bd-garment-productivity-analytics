# Power BI report: layout spec

Open `powerbi/P1_Garment.pbip` (Power BI Project format, so the report is stored as text files).

The data source paths in Power Query are absolute. On another computer, change the three paths in
Transform data -> Advanced editor to your `powerbi/data` folder, then Refresh.

## Model

| Table | Source | Key |
|---|---|---|
| fact_production | `powerbi/data/fact_production.csv` | one row per team per day |
| dim_team | `powerbi/data/dim_team.csv` | team_key |
| dim_date | `powerbi/data/dim_date.csv` | date (mark as date table) |

After loading, check in Power Query that `fact_production[idle_time]` is **Decimal number**. Power BI
detects it as Whole number from the first rows and silently rounds values such as 3.5. The total stays
874 either way, so only a per-team check shows the error.

Relationships (one to many, single direction):
`dim_team[team_key]` -> `fact_production[team_key]`, `dim_date[date]` -> `fact_production[date]`

## Formats

| Measures | Format |
|---|---|
| % Days Target Met, % Met Days Near Target, % Met First Half, % Met Second Half, Cumulative Idle % | Percentage, 1 decimal |
| Avg Target, Avg Actual, Productivity Gap, Shortfall per Day, Rolling 7D Productivity | Decimal, 3 places |
| Team Days, Days Met, Days Missed, Idle Days, Team Rank | Whole number |
| OT per Worker, Idle Time, Avg Incentive, Change in % Met (points), Idle Min per Worker | Decimal, 1 place |

Hide `Rank Score` (helper).

## Check values (from `scripts/06_export_powerbi.py`)

| | All | Finishing | Sewing |
|---|---|---|---|
| Team Days | 1197 | 506 | 691 |
| Days Missed | 323 | 204 | 119 |
| % Days Target Met | 73.0% | 59.7% | 82.8% |
| Productivity Gap | 0.005 | 0.016 | -0.003 |
| Shortfall per Day | -0.050 | -0.076 | -0.030 |
| % Met Days Near Target | 45.1% | 1.7% | 68.0% |
| OT per Worker | 149.5 | 183.0 | 125.1 |
| Idle Time | 874.0 | blank or 0 | 874.0 |
| Idle Days | 18 | blank | 18 |

## Style

Finishing = orange `#EB6834`, sewing = blue `#2A78D6`. Highlight below-target cells in light red `#F8CBAD`.
Every page: title at the top, slicers in one row under it, 16:9.
Do not use pie charts or two y-axes.

Theme: `powerbi/theme_p1.json` (View -> Themes -> Browse for themes). Canvas 1280 x 720.
Every page has a navy side bar (`#1F2A44`, 200 px wide) with the report title, a vertical page
navigator and a "Clear all slicers" button. Page 1 uses the `Headline` measure in a card as a
title that changes with the slicers. Target lines are grey and dashed; red is used only for
below-target values.

## Page 1: Factory Overview

Question: how far are we from target, and is it getting better?
Headline card (`Headline` measure), department and week slicers, 4 KPI cards, line chart
(7-day actual vs target), bar chart by department, department table with data bars, note.

## Page 2: Team Scorecard

Question: which teams need attention?
Department slicer, 24-team table sorted weakest first (red: gap below 0, change of -20 points or
lower), bar chart of % met by team.

## Page 3: Idle and Overtime

Question: do idle time or overtime explain the misses?
Idle time by team (only teams above 0) with a running-share table, % met by overtime band and
department, average overtime per worker, note.

## Page 4: Incentive vs Output (page filter: sewing)

Question: how do incentive and style changes relate to output?
Scatter of incentive against actual productivity (one dot per `row_id`), % met by incentive group
and by number of style changes, note that these are not causal results.

## Screenshots

`images/pbi_1_overview.png`, `images/pbi_2_scorecard.png`, `images/pbi_3_idle_overtime.png`,
`images/pbi_4_incentive.png`.
