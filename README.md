# Garment Line Productivity Analysis

Which sewing and finishing teams in a Bangladeshi garment factory miss their daily productivity target,
by how much, and what in the data goes along with the misses?

Tools: Python (pandas), PostgreSQL, Excel, Power BI.

![Power BI overview](images/pbi_1_overview.png)

## Business question

A production manager sets a daily productivity target for every team. The questions:

1. How often do teams reach target, and how far off are they when they miss?
2. Which teams need attention, and is that stable over time?
3. Do overtime, idle time, incentive or style changes go along with missed days?

## Data and limitations

Source: Productivity Prediction of Garment Employees, UCI Machine Learning Repository (ID 597),
licensed under CC BY 4.0. DOI: [10.24432/C51S6D](https://doi.org/10.24432/C51S6D)

- 1197 rows, one row per team per day, 2015-01-01 to 2015-03-11 (10 weeks).
- 24 teams: 12 sewing, 12 finishing.
- Productivity is a share of standard output (0 to about 1), not pieces.
- Finishing has no incentive, style change, idle time or work-in-progress recorded, so those parts apply to sewing only.
- Idle time is recorded on only 18 rows, possibly in mixed units.
- There is no cost data, so the analysis does not estimate money lost.
- The data shows associations. It cannot show what causes a miss.

## Cleaning decisions

No rows were removed. The main changes: one department spelling fixed (`sweing` to `sewing`, trailing
spaces removed), `quarter` renamed to `week_of_month`, overtime and incentive swapped back for 10
finishing rows on 2015-03-09, and one target of 0.07 read as 0.70. The last two are inferences and are
flagged in the data. Full list with reasons and row counts: [decision_log.md](decision_log.md).

## Method

| Step | File |
|---|---|
| Download, profile and clean | `scripts/00_download.py`, `01_profile.py`, `02_clean.py` |
| Load into PostgreSQL and run SQL (CTEs, LAG, RANK, gaps-and-islands for miss streaks) | `scripts/03_load_db.py`, `04_run_queries.py`, `sql/` |
| Analysis and charts | `notebooks/analysis.ipynb` |
| Excel variance report (formulas, PivotTable, XLOOKUP team card) | `excel/Daily_Production_Variance_Report.xlsx` |
| Power BI report (star schema, DAX measures) | `powerbi/P1_Garment.pbip` |

A day counts as "target met" when actual productivity is at or above the target. The gap is actual
minus target. The DAX measures were checked against pandas and SQL for all 24 teams.

## Findings (DRAFT)

1. **Sewing meets target more often, but mostly by a very small margin.** Sewing met target on 82.8% of
   team days against 59.7% for finishing. But 68.0% of sewing's met days were within 0.005 of target,
   and the sewing mean gap is slightly negative (-0.003). The share of days met alone overstates how
   comfortable sewing is.
2. **A few finishing teams account for the weakest results.** FIN-06 is lowest on share of days met
   (31.4%), mean gap (-0.095) and shortfall per day (-0.162). FIN-08 had the longest run of missed
   days: 19 recorded days in a row, from 2015-01-01 to 2015-01-22.
3. **Team rankings change over time.** The share of days met in the first half and the second half is
   only moderately related across teams (Spearman rho 0.567). FIN-09 fell from 86.4% to 29.2% and FIN-10
   from 84.6% to 23.5%, while FIN-12 rose from 38.5% to 74.1%.
4. **Incentive goes with output, but probably as a result of it.** In sewing, days with incentive met
   target 91.6% of the time against 35.2% without (incentive vs productivity r = 0.808). Incentive is
   likely paid for output already achieved, so this does not show that more incentive raises output.
5. **Overtime shows no clear link; idle time and style changes do, on smaller samples.** Sewing overtime
   per worker vs productivity: r = -0.002. Sewing days with idle time met target 22.2% of the time
   against 84.4% (18 days only). Days with no style change met target 85.7% of the time against 69.3%
   with one change.

## Recommendations (DRAFT)

1. Report the mean gap next to the share of days met, so teams that only just reach target are visible.
2. Review FIN-06, FIN-07 and FIN-08 first, and look at what changed for FIN-09 and FIN-10 in the second half.
3. Use a recent window (for example the last four weeks) when ranking teams, not the whole period.
4. Start recording incentive, style changes and idle time for finishing, and record idle time in one unit,
   so the causes of finishing misses can be studied.
5. Before using incentive to push output, test it on a few teams, because this data cannot show the direction.

## Screenshots

| Power BI | |
|---|---|
| ![Overview](images/pbi_1_overview.png) | ![Team scorecard](images/pbi_2_scorecard.png) |
| ![Idle and overtime](images/pbi_3_idle_overtime.png) | ![Incentive](images/pbi_4_incentive.png) |

Excel team scorecard:

![Excel scorecard](images/excel_scorecard.png)

## How to reproduce

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/00_download.py
python scripts/01_profile.py
python scripts/02_clean.py
```

SQL part: create an empty PostgreSQL database `garment_db`. `03_load_db.py` creates the table from
`sql/00_schema.sql`. The scripts connect as user `postgres` on localhost and read the password from a
`pgpass.conf` file, not from the code.

```
python scripts/03_load_db.py
python scripts/04_run_queries.py
python scripts/06_export_powerbi.py
```

Then open `notebooks/analysis.ipynb` and run all cells. The Excel file is built by
`scripts/05_build_excel.py`, but its PivotTable was added by hand, so running the script again removes it.

Power BI: open `powerbi/P1_Garment.pbip` in Power BI Desktop. The data paths in Power Query point to
this folder on my computer; change them to your `powerbi/data` folder and refresh. See
[powerbi/layout_spec.md](powerbi/layout_spec.md).
