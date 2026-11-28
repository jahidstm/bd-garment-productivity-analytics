# Raw findings (not final wording)

Every number below is printed by `notebooks/analysis.ipynb`.
1197 rows, 24 teams, 2015-01-01 to 2015-03-11.

Strength labels: **strong** (large and consistent), **weak**, **uncertain** (possibly coincidental or too little data).
Rows from the same team are not independent, so p-values are optimistic. None of these show cause.

## 1. Departments and teams

| Department | Rows | Target met | Mean gap | Median gap |
|---|---|---|---|---|
| Finishing | 506 | 59.7% | +0.0156 | +0.0520 |
| Sewing | 691 | 82.8% | -0.0029 | +0.0004 |

- Sewing: 389 of 572 "met" rows (68.0%) are within 0.005 of target. Finishing: 5 of 302 (1.7%).
- Mean shortfall on missed days: finishing -0.189 (204 rows), sewing -0.175 (119 rows).
- "Worst team" depends on the measure:

| Measure | Lowest 5 |
|---|---|
| Share of days met | FIN-06 31.4%, FIN-08 35.8%, FIN-07 41.5%, FIN-11 48.3%, FIN-09 56.5% |
| Mean gap | FIN-06 -0.095, SEW-07 -0.059, FIN-09 -0.052, SEW-08 -0.047, FIN-07 -0.045 |
| Shortfall per recorded day | FIN-06 -0.162, FIN-11 -0.119, FIN-07 -0.110, FIN-09 -0.104, FIN-08 -0.103 |

- FIN-06 is lowest on all three. **Strong** (35 days).
- FIN-07 appears in all three lists. **Strong to moderate**.
- Stability: share met in the first half (to 2015-02-04) and second half is only moderately related across
  teams (Spearman rho=0.567, p=0.004, n=24). Examples: FIN-09 86.4% to 29.2%, FIN-10 84.6% to 23.5%,
  FIN-12 38.5% to 74.1%. A ranking over the whole period hides recent change.

## 2. Incentive (sewing only)

| Group | n | Mean productivity | Target met |
|---|---|---|---|
| Incentive = 0 | 108 | 0.526 | 35.2% |
| Incentive > 0 | 583 | 0.758 | 91.6% |

- Paid rows: incentive vs productivity r=0.808, rho=0.827 (n=583). Within team: r=0.796.
- Inside single target levels: r=0.595 (0.70), 0.854 (0.75), 0.811 (0.80).
- Incentive vs target: r=0.515, so higher targets also go with higher incentive.
- **Strong association, direction unknown.** Incentive is probably calculated from output achieved,
  and the scatter shows fixed incentive steps. It is not evidence that raising incentive raises productivity.

## 3. Overtime

- Overtime per worker vs productivity: sewing r=-0.002 (p=0.95, n=691). Finishing r=-0.113 (p=0.011),
  but Spearman rho=-0.041 (p=0.36), n=506.
- Median productivity by overtime band stays between 0.75 and 0.82.
- **No meaningful relationship found.** The finishing Pearson value is **uncertain** (not confirmed by rank correlation).
- The bands with 0 and over 180 minutes in sewing are small (n=21 and n=17).

## 4. Idle time

- Recorded on 18 of 1197 rows, all sewing. Total 874.0 (units as recorded).
- By team: SEW-08 35.9%, SEW-07 32.7%, SEW-04 17.2%, SEW-05 11.2% (cumulative 97.0%).
- By date: 2015-02-07 65.2% and 2015-02-04 27.5% (cumulative 92.7%).
- Sewing days with idle time: median productivity 0.487, target met 22.2% (n=18).
  Without: 0.751 and 84.4% (n=673). Mann-Whitney p=1.9e-07.
- Lower output on idle days: **moderate**, on a small sample.
- The Pareto shares: **uncertain**. They are driven by the four large values on two dates, and the values may be
  in different units.
- Idle time cannot explain most misses: 18 idle rows against 119 missed sewing rows.

## 5. Style changes (sewing only)

| Style changes | n | Median productivity | Mean gap | Target met |
|---|---|---|---|---|
| 0 | 544 | 0.800 | +0.008 | 85.7% |
| 1 | 114 | 0.651 | -0.047 | 69.3% |
| 2 | 33 | 0.701 | -0.026 | 81.8% |

- None vs one or more: Mann-Whitney p=1.3e-20.
- Inside the 11 teams with both kinds of day, 10 were lower on change days (median difference -0.129).
- **Moderate to strong association.** Not a steady dose effect (2 changes is not worse than 1), and other
  differences on those days (such as the product being sewn) are not controlled.

## Not answered by this data

- Why sewing output sits so close to target.
- Why finishing teams miss: finishing has no incentive, style change, idle time or wip recorded.
  Overtime is the only candidate driver available, and it showed no clear link.
- Cost of a miss in money.
