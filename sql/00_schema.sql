-- One row per date and team. Source: data/processed/garment_clean.csv
DROP TABLE IF EXISTS production;
CREATE TABLE production (
    row_id                integer PRIMARY KEY,
    date                  date    NOT NULL,
    week_of_month         integer NOT NULL,
    department            text    NOT NULL,
    day                   text    NOT NULL,
    team                  integer NOT NULL,
    targeted_productivity numeric NOT NULL,
    smv                   numeric NOT NULL,
    wip                   numeric,           -- empty for finishing
    over_time             integer NOT NULL,
    incentive             integer NOT NULL,
    idle_time             numeric NOT NULL,
    idle_men              integer NOT NULL,
    no_of_style_change    integer NOT NULL,
    no_of_workers         numeric NOT NULL,
    actual_productivity   numeric NOT NULL,
    ot_incentive_swapped  integer NOT NULL,
    target_corrected      integer NOT NULL,
    productivity_over_1   integer NOT NULL,
    team_key              text    NOT NULL,
    target_met            integer NOT NULL,
    productivity_gap      numeric NOT NULL,
    week_start            date    NOT NULL,
    UNIQUE (date, team_key)
);
