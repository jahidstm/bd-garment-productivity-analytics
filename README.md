# Which garment teams miss their daily target, and why?

A garment factory sets every sewing and finishing team a daily productivity target. I looked at ten weeks of
production records from a factory in Bangladesh to see how often teams miss, by how much, and what goes along
with the bad days.

I used Python, PostgreSQL, Excel and Power BI.

![Power BI overview](images/pbi_1_overview.png)

## The question

I framed it as a request from the factory's production manager:

- How often do teams reach target, and how far off are they when they don't?
- Which teams need attention, and does that stay the same over time?
- Do overtime, idle time, incentive or style changes go along with missed days?

## What I found

**Sewing looks better than it is.** Sewing met target on 82.8% of team days, against 59.7% in finishing. But
68.0% of sewing's "met" days were within 0.005 of the target, and the average sewing gap is slightly negative
(-0.003). A small dip would turn many of those days into misses, so I would always read the share of days met
together with the size of the gap.

**A few finishing teams account for the worst results.** FIN-06 is last on every measure I used: it met target
on 31.4% of its days, with an average gap of -0.095. FIN-08 missed 19 recorded days in a row, from
1 to 22 January.

**Rankings change over time.** A team's record in the first half of the period only partly predicts the second
half (Spearman rho 0.567). FIN-09 dropped from 86.4% of days met to 29.2%, and FIN-10 from 84.6% to 23.5%,
while FIN-12 went the other way, from 38.5% to 74.1%. A ranking over the whole period hides this.

**Incentive moves with output, but probably because of it.** In sewing, days with an incentive met target 91.6%
of the time, against 35.2% without (correlation 0.808). Incentive is most likely paid for output already
achieved, so this does not show that paying more would raise output.

**Overtime shows no clear link. Idle time and style changes do, on smaller samples.** Overtime per worker and
productivity are unrelated in sewing (r = -0.002). Sewing days with idle time met target only 22.2% of the time,
against 84.4%, but there are just 18 such days. Days without a style change met target 85.7% of the time,
against 69.3% with one change.

## What I would suggest

1. Report the average gap next to the share of days met, so teams that only just reach target are visible.
2. Start with FIN-06, FIN-07 and FIN-08, and find out what changed for FIN-09 and FIN-10 in February.
3. Rank teams on a recent window, such as the last four weeks, rather than the whole period.
4. Record incentive, style changes and idle time for finishing as well, and idle time in one unit. Without
   them, the reasons for finishing's misses cannot be studied.
5. If incentive is to be used to lift output, test it with a few teams first. This data cannot show which way
   the effect runs.

## Data and its limits

Source: Productivity Prediction of Garment Employees, UCI Machine Learning Repository (ID 597),
licensed under CC BY 4.0. DOI: [10.24432/C51S6D](https://doi.org/10.24432/C51S6D)

- 1,197 rows, one per team per day, from 1 January to 11 March 2015.
- 24 teams: 12 sewing and 12 finishing.
- Productivity is a share of standard output (about 0 to 1), not a count of pieces.
- Finishing has no incentive, style change, idle time or work-in-progress recorded, so those parts cover
  sewing only.
- Idle time appears on only 18 rows, and the values may be in mixed units.
- There is no cost data, so I have not put a money value on the misses.
- Everything here is an association. The data cannot show what causes a miss.

## Cleaning

No rows were removed. I fixed the department spelling (`sweing` and trailing spaces), renamed `quarter` to
`week_of_month` because that is what it holds, swapped overtime and incentive back on 10 finishing rows of
9 March where they looked as if they had been entered in the wrong columns, and read one target of 0.07 as 0.70. The last
two are judgement calls, so those rows are flagged in the data. Every decision, with the reason and the number
of rows affected, is in [decision_log.md](decision_log.md).

## How it was built

| Step | Where |
|---|---|
| Download, profile and clean | `scripts/00_download.py`, `01_profile.py`, `02_clean.py` |
| SQL: weekly roll-up with CTEs, week-on-week change with `LAG`, `RANK` within department, longest miss streaks (gaps and islands) | `sql/`, `scripts/03_load_db.py`, `04_run_queries.py` |
| Analysis and charts | `notebooks/analysis.ipynb` |
| Excel variance report with formulas, a PivotTable and an `XLOOKUP` team card | `excel/Daily_Production_Variance_Report.xlsx` |
| Power BI report, four pages | `powerbi/P1_Garment.pbip` |

A day counts as "target met" when actual productivity is at or above target. The gap is actual minus target.
I checked the Power BI measures against the pandas and SQL results for all 24 teams.

## Dashboard

| | |
|---|---|
| ![Overview](images/pbi_1_overview.png) | ![Team scorecard](images/pbi_2_scorecard.png) |
| ![Idle and overtime](images/pbi_3_idle_overtime.png) | ![Incentive](images/pbi_4_incentive.png) |

The Excel team scorecard:

![Excel scorecard](images/excel_scorecard.png)

## Run it yourself

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/00_download.py
python scripts/01_profile.py
python scripts/02_clean.py
```

For the SQL steps, create an empty PostgreSQL database called `garment_db`. `03_load_db.py` creates the table
from `sql/00_schema.sql`. The scripts connect as `postgres` on localhost and take the password from
`pgpass.conf`.

```
python scripts/03_load_db.py
python scripts/04_run_queries.py
python scripts/06_export_powerbi.py
```

Then run `notebooks/analysis.ipynb`. The Excel file comes from `scripts/05_build_excel.py`, but I added its
PivotTable by hand, so running the script again removes it.

To open the dashboard, open `powerbi/P1_Garment.pbip`, point the data paths in Transform data to your own
`powerbi/data` folder and refresh. Details are in [powerbi/layout_spec.md](powerbi/layout_spec.md).
