# Power BI report: layout spec

File to build: `powerbi/P1_Garment.pbix`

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

## Page 1: Factory Overview

Question: how far are we from target, and is it getting better?

| Position | Visual | Fields |
|---|---|---|
| Top | Slicers | dim_team[department], dim_date[week_start] |
| Row 1 | 4 cards | % Days Target Met, Productivity Gap, Days Missed, % Met Days Near Target |
| Middle left (wide) | Line chart | X: dim_date[date]; Y: Rolling 7D Productivity, Avg Target |
| Middle right | Clustered bar | Y: dim_team[department]; X: % Days Target Met |
| Bottom | Table | department, Team Days, Days Missed, % Days Target Met, Productivity Gap, Shortfall per Day |

Text box: "Many sewing days are only just above target; read % met together with the gap."

## Page 2: Team Scorecard

Question: which teams need attention?

| Position | Visual | Fields |
|---|---|---|
| Top | Slicer | dim_team[department] |
| Main | Table | team_key, department, Team Rank, Team Days, Days Missed, % Days Target Met, Productivity Gap, Shortfall per Day, % Met First Half, % Met Second Half, Change in % Met (points) |
| Right | Bar chart | Y: team_key; X: % Days Target Met; sorted ascending |

Conditional formatting on the table: Productivity Gap below 0 -> red background;
Change in % Met (points) at -20 or lower -> red background.

## Page 3: Idle and Overtime

Question: do idle time or overtime explain the misses?

| Position | Visual | Fields |
|---|---|---|
| Left top | Column chart | X: team_key; Y: Idle Time; Tooltips: Cumulative Idle %, Idle Days; filter: Idle Time > 0; sorted descending |
| Left bottom | Table | team_key, Idle Time, Cumulative Idle %, Idle Days |
| Right | Clustered column | X: ot_band; Y: % Days Target Met; Legend: department |
| Right bottom | Card or table | OT per Worker by department |

Text box: "Idle time appears on 18 of 1197 rows, all sewing, possibly in mixed units. Treat as incidents."

## Page 4: Incentive vs Output (sewing only)

Page filter: dim_team[department] = sewing

| Position | Visual | Fields |
|---|---|---|
| Left (wide) | Scatter | X: fact_production[incentive] (don't summarize); Y: fact_production[actual_productivity] (don't summarize); Details: row_id; Legend: incentive_group |
| Right top | Clustered column | X: incentive_group; Y: % Days Target Met |
| Right bottom | Column chart | X: fact_production[no_of_style_change]; Y: % Days Target Met; Tooltips: Team Days |

Text box: "Incentive is probably paid for output already achieved. This does not show that raising incentive raises output."

## Screenshots

Save as `images/pbi_1_overview.png`, `images/pbi_2_scorecard.png`, `images/pbi_3_idle_overtime.png`,
`images/pbi_4_incentive.png`.
