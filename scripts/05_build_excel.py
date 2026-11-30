# Build excel/Daily_Production_Variance_Report.xlsx. All summary cells are Excel formulas.
# Running this again replaces the file, including any PivotTable added by hand.
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "garment_clean.csv", parse_dates=["date", "week_start"])

BOLD = Font(bold=True)
TITLE = Font(bold=True, size=14)
HEAD = PatternFill("solid", fgColor="D9E1F2")
BAD = PatternFill(fill_type="solid", bgColor="F8CBAD")  # conditional formats use bgColor
INPUT = PatternFill("solid", fgColor="FFF2CC")
PCT, NUM3, NUM1, DATE = "0.0%", "0.000;-0.000;0.000", "#,##0.0", "yyyy-mm-dd"


def header(ws, row, names, widths=None):
    for col, name in enumerate(names, 1):
        cell = ws.cell(row, col, name)
        cell.font, cell.fill = BOLD, HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for col, width in enumerate(widths or [], 1):
        ws.column_dimensions[ws.cell(row, col).column_letter].width = width


def put(ws, row, values, formats):
    for col, (value, fmt) in enumerate(zip(values, formats), 1):
        cell = ws.cell(row, col, value)
        if fmt:
            cell.number_format = fmt


def flag(ws, cells, formula):
    ws.conditional_formatting.add(cells, FormulaRule(formula=[formula], fill=BAD))


wb = Workbook()

# ---------- Data ----------
data = wb.active
data.title = "Data"
data.append(list(df.columns))
for record in df.astype(object).where(df.notna(), None).itertuples(index=False):
    data.append([v.to_pydatetime() if isinstance(v, pd.Timestamp) else v for v in record])
for col, name in enumerate(df.columns, 1):
    letter = data.cell(1, col).column_letter
    data.column_dimensions[letter].width = max(11, len(name) + 2)
    if name in ("date", "week_start"):
        for cell in data[letter][1:]:
            cell.number_format = DATE
table = Table(displayName="tblData", ref=f"A1:{data.cell(len(df) + 1, len(df.columns)).coordinate}")
table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
data.add_table(table)
data.freeze_panes = "A2"

# ---------- Daily Variance ----------
daily = wb.create_sheet("Daily Variance")
daily["A1"] = "Daily production variance (actual minus target)"
daily["A1"].font = TITLE
daily["A2"] = "Red = the department's average was below its average target that day."
header(daily, 4, ["Date", "Department", "Teams reported", "Avg target", "Avg actual", "Variance",
                  "Teams met target", "% teams met", "Idle time", "Overtime minutes"],
       [12, 12, 10, 11, 11, 11, 11, 11, 10, 12])
pairs = df[["date", "department"]].drop_duplicates().sort_values(["date", "department"])
for r, (day, dept) in enumerate(pairs.itertuples(index=False), 5):
    match = f"tblData[date],$A{r},tblData[department],$B{r}"
    put(daily, r, [
        day.to_pydatetime(), dept,
        f"=COUNTIFS({match})",
        f"=AVERAGEIFS(tblData[targeted_productivity],{match})",
        f"=AVERAGEIFS(tblData[actual_productivity],{match})",
        f"=E{r}-D{r}",
        f"=SUMIFS(tblData[target_met],{match})",
        f"=G{r}/C{r}",
        f"=SUMIFS(tblData[idle_time],{match})",
        f"=SUMIFS(tblData[over_time],{match})",
    ], [DATE, None, "0", NUM3, NUM3, NUM3, "0", PCT, NUM1, "#,##0"])
last_daily = 4 + len(pairs)
flag(daily, f"A5:J{last_daily}", "$F5<0")
daily.auto_filter.ref = f"A4:J{last_daily}"
daily.freeze_panes = "A5"

# ---------- Team Scorecard ----------
score = wb.create_sheet("Team Scorecard")
score["A1"] = "Team scorecard"
score["A1"].font = TITLE
score["A2"] = "Rank 1 = lowest share of days met in the department. Red = below the department's overall share."
score["A3"] = "Split date (second half starts after this day)"
first, last = df.date.min(), df.date.max()
score["E3"] = (first + (last - first) / 2).normalize().to_pydatetime()
score["E3"].number_format, score["E3"].fill = DATE, INPUT
names = ["Team", "Department", "Days", "Days missed", "% days met", "Dept % met", "Mean gap",
         "Shortfall per day", "Rank in dept", "% met first half", "% met second half", "Change (points)",
         "Idle time", "OT minutes per worker (avg day)", "Status"]
header(score, 5, names, [10, 12, 7, 9, 12, 10, 10, 11, 8, 11, 11, 10, 9, 14, 20])
teams = sorted(df.team_key.unique())
top, bottom = 6, 5 + len(teams)
for r, team in enumerate(teams, top):
    me = f"tblData[team_key],$A{r}"
    put(score, r, [
        team,
        f"=_xlfn.XLOOKUP($A{r},tblData[team_key],tblData[department])",
        f"=COUNTIFS({me})",
        f'=COUNTIFS({me},tblData[target_met],0)',
        f"=SUMIFS(tblData[target_met],{me})/C{r}",
        f"=SUMIFS(tblData[target_met],tblData[department],B{r})/COUNTIFS(tblData[department],B{r})",
        f"=AVERAGEIFS(tblData[productivity_gap],{me})",
        f'=SUMIFS(tblData[productivity_gap],{me},tblData[productivity_gap],"<0")/C{r}',
        # same tie-break as sql/03_team_rank.sql: share met, then mean gap
        f'=1+COUNTIFS($B${top}:$B${bottom},B{r},$E${top}:$E${bottom},"<"&E{r})'
        f'+COUNTIFS($B${top}:$B${bottom},B{r},$E${top}:$E${bottom},E{r},$G${top}:$G${bottom},"<"&G{r})',
        f'=IFERROR(AVERAGEIFS(tblData[target_met],{me},tblData[date],"<="&$E$3),"-")',
        f'=IFERROR(AVERAGEIFS(tblData[target_met],{me},tblData[date],">"&$E$3),"-")',
        f'=IFERROR((K{r}-J{r})*100,"-")',
        f"=SUMIFS(tblData[idle_time],{me})",
        f"=SUMPRODUCT((tblData[team_key]=A{r})*tblData[over_time]/tblData[no_of_workers])/C{r}",
        f'=IF(E{r}<F{r},"Below department",IF(G{r}<0,"Negative mean gap","OK"))',
    ], [None, None, "0", "0", PCT, PCT, NUM3, NUM3, "0", PCT, PCT, "+0.0;-0.0;0.0", NUM1, NUM1, None])
flag(score, f"E{top}:E{bottom}", f"$E{top}<$F{top}")
flag(score, f"G{top}:G{bottom}", f"$G{top}<0")
flag(score, f"L{top}:L{bottom}", f"AND(ISNUMBER($L{top}),$L{top}<=-20)")
flag(score, f"O{top}:O{bottom}", f'$O{top}<>"OK"')
score.auto_filter.ref = f"A5:O{bottom}"
score.freeze_panes = "B6"

# lookup card: pick a team, XLOOKUP pulls its row
card = bottom + 3
score.cell(card, 1, "Team lookup").font = TITLE
score.cell(card + 1, 1, "Pick a team:")
pick = score.cell(card + 1, 3, teams[0])
pick.fill, pick.font = INPUT, BOLD
choices = DataValidation(type="list", formula1=f"=$A${top}:$A${bottom}", allow_blank=False)
score.add_data_validation(choices)
choices.add(pick)
for i, (label, column, fmt) in enumerate([("% days met", "E", PCT), ("Days missed", "D", "0"),
                                          ("Mean gap", "G", NUM3), ("Rank in dept", "I", "0"),
                                          ("Status", "O", None)], card + 2):
    score.cell(i, 1, label)
    cell = score.cell(i, 3, f"=_xlfn.XLOOKUP($C${card + 1},$A${top}:$A${bottom},${column}${top}:${column}${bottom})")
    if fmt:
        cell.number_format = fmt

# ---------- Idle Pareto ----------
idle = wb.create_sheet("Idle Pareto")
idle["A1"] = "Idle time by sewing team (Pareto)"
idle["A1"].font = TITLE
idle["A2"] = "Small sample: few rows have idle time, and the values may be in mixed units. Treat as an incident list."
idle["A3"] = "Rows with idle time"
idle["C3"] = '=COUNTIFS(tblData[idle_time],">0")'
header(idle, 5, ["Team", "Idle time", "Share of total", "Cumulative share", "Idle rows"], [12, 11, 13, 15, 10])
sewing_teams = sorted(df.loc[df.department == "sewing", "team_key"].unique())
n = len(sewing_teams)
# helper columns H:I hold unsorted totals; the tiny ROW() term keeps ties distinct
header_cells = {"H5": "Helper: team", "I5": "Helper: sort key"}
for ref, text in header_cells.items():
    idle[ref] = text
    idle[ref].font = BOLD
idle.column_dimensions["H"].width, idle.column_dimensions["I"].width = 13, 17
for i, team in enumerate(sewing_teams, 6):
    idle.cell(i, 8, team)
    idle.cell(i, 9, f"=SUMIFS(tblData[idle_time],tblData[team_key],H{i})+(1000-ROW())/1000000000")
end = 5 + n
for r in range(6, end + 1):
    put(idle, r, [
        f"=_xlfn.XLOOKUP(LARGE($I$6:$I${end},ROWS($A$6:A{r})),$I$6:$I${end},$H$6:$H${end})",
        f"=SUMIFS(tblData[idle_time],tblData[team_key],A{r})",
        f"=B{r}/SUM($B$6:$B${end})",
        f"=SUM($B$6:B{r})/SUM($B$6:$B${end})",
        f'=COUNTIFS(tblData[team_key],A{r},tblData[idle_time],">0")',
    ], [None, NUM1, PCT, PCT, "0"])
chart = BarChart()
chart.title, chart.legend, chart.varyColors = "Idle time by sewing team (units as recorded)", None, False
chart.add_data(Reference(idle, min_col=2, min_row=5, max_row=end), titles_from_data=True)
chart.set_categories(Reference(idle, min_col=1, min_row=6, max_row=end))
chart.x_axis.delete = chart.y_axis.delete = False
chart.width, chart.height = 18, 8
idle.add_chart(chart, f"A{end + 2}")

# ---------- Notes ----------
notes = wb.create_sheet("Notes")
notes.column_dimensions["A"].width = 110
for line in [
    "Source: Productivity Prediction of Garment Employees, UCI Machine Learning Repository (ID 597), CC BY 4.0, DOI 10.24432/C51S6D.",
    "Period: 2015-01-01 to 2015-03-11. One row is one team on one day. Cleaning rules: decision_log.md.",
    "Target met: actual_productivity >= targeted_productivity. Variance and gap: actual minus target.",
    "Shortfall per day: sum of negative gaps divided by all recorded days.",
    "Many sewing days are only slightly above target, so read % days met together with the mean gap.",
    "Finishing has no incentive, style change, idle time or work-in-progress recorded.",
    "No cost data: the report does not estimate money lost.",
    "Yellow cells are inputs (split date on Team Scorecard, team picker).",
]:
    notes.append([line])
    notes.cell(notes.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")

for ws in wb.worksheets[1:]:
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

out = ROOT / "excel" / "Daily_Production_Variance_Report.xlsx"
wb.save(out)
print("saved", out.name, "| data rows", len(df), "| daily rows", len(pairs), "| teams", len(teams))
