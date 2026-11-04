# Player-level and Combine correlations

Players: DE/OLB with ≥ 100 regular-season EDGE rushes → **30**. Of these, with hoop 29, pass rush drill 30, body control 28, any bend drill 30, 10-yd split 21. Combine speed scores are signed so + = faster.

## Combine drills agree with each other? (all players who ran both, mostly DL)

|                 |   hoop |   pass_rush_drill |   body_control |
|:----------------|-------:|------------------:|---------------:|
| hoop            |   1.00 |              0.52 |           0.40 |
| pass_rush_drill |   0.52 |              1.00 |           0.31 |
| body_control    |   0.40 |              0.31 |           1.00 |


Players per pair:

|                 |   hoop |   pass_rush_drill |   body_control |
|:----------------|-------:|------------------:|---------------:|
| hoop            |    109 |               109 |            106 |
| pass_rush_drill |    109 |               118 |            111 |
| body_control    |    106 |               111 |            111 |


## How repeatable are the game-side player numbers?

|                                      |   reliability (split-half, Spearman-Brown) |
|:-------------------------------------|-------------------------------------------:|
| pressure rate                        |                                       0.77 |
| mean peak xP (≤ 3 s)                 |                                       0.95 |
| mean xP rise (≤ 3 s)                 |                                       0.96 |
| get-off speed at 0.5 s               |                                       0.97 |
| sustained speed (0.5–2.0 s)          |                                       0.96 |
| game bend (p90 lateral accel, ≤ 2 s) |                                       0.93 |
| speed through turn (≤ 2 s)           |                                       0.89 |
| turn tightness (≤ 2 s)               |                                       0.65 |
| share of rushes with a turn by 2 s   |                                       0.88 |


## Correlations

| group                                           | x               | y               |   n |     r | 95% CI         |    p |   spearman |
|:------------------------------------------------|:----------------|:----------------|----:|------:|:---------------|-----:|-----------:|
| Outline: drill lateral accel → game curve accel | hoop            | game_bend       |  29 |  0.15 | -0.23 to +0.49 | 0.44 |       0.15 |
|                                                 | pass_rush_drill | game_bend       |  30 | -0.14 | -0.47 to +0.24 | 0.47 |      -0.26 |
|                                                 | body_control    | game_bend       |  28 | -0.16 | -0.50 to +0.23 | 0.42 |      -0.26 |
|                                                 | combine_bend    | game_bend       |  30 | -0.07 | -0.42 to +0.30 | 0.71 |      -0.11 |
|                                                 | combine_bend    | game_turn_speed |  30 | -0.01 | -0.37 to +0.35 | 0.94 |      -0.10 |
| Outline: 10-yd split → game get-off             | ten_yd_split_z  | getoff_speed    |  21 |  0.52 | +0.11 to +0.77 | 0.02 |       0.49 |
|                                                 | forty_z         | getoff_speed    |  21 |  0.36 | -0.09 to +0.68 | 0.11 |       0.37 |
| Outline: get-off → curve speed (game)           | getoff_speed    | game_turn_speed |  30 |  0.56 | +0.25 to +0.76 | 0.00 |       0.44 |
|                                                 | getoff_speed    | game_bend       |  30 |  0.50 | +0.17 to +0.73 | 0.01 |       0.49 |
| Separate traits at the Combine?                 | ten_yd_split_z  | combine_bend    |  21 | -0.24 | -0.61 to +0.21 | 0.29 |      -0.35 |
| Link A, player level                            | getoff_speed    | pressure_rate   |  30 |  0.58 | +0.27 to +0.78 | 0.00 |       0.49 |
|                                                 | game_bend       | pressure_rate   |  30 |  0.46 | +0.12 to +0.70 | 0.01 |       0.45 |
|                                                 | game_turn_speed | pressure_rate   |  30 |  0.50 | +0.18 to +0.73 | 0.00 |       0.45 |
|                                                 | game_tightness  | pressure_rate   |  30 | -0.06 | -0.41 to +0.30 | 0.74 |       0.03 |
|                                                 | getoff_speed    | peak_xp         |  30 |  0.50 | +0.18 to +0.73 | 0.00 |       0.45 |
|                                                 | game_bend       | peak_xp         |  30 |  0.62 | +0.33 to +0.80 | 0.00 |       0.63 |
|                                                 | game_turn_speed | peak_xp         |  30 |  0.61 | +0.33 to +0.80 | 0.00 |       0.59 |
| Combine straight to outcome                     | combine_bend    | pressure_rate   |  30 | -0.02 | -0.38 to +0.34 | 0.92 |      -0.09 |
|                                                 | combine_bend    | peak_xp         |  30 | -0.13 | -0.47 to +0.24 | 0.49 |      -0.19 |
|                                                 | ten_yd_split_z  | pressure_rate   |  21 |  0.42 | -0.01 to +0.72 | 0.06 |       0.44 |
|                                                 | ten_yd_split_z  | peak_xp         |  21 |  0.53 | +0.13 to +0.78 | 0.01 |       0.54 |


Sensitivity, ≥ 50 rushes (42 players):

| x               | y               |   n |     r | 95% CI         |    p |   spearman |
|:----------------|:----------------|----:|------:|:---------------|-----:|-----------:|
| hoop            | game_bend       |  39 |  0.11 | -0.21 to +0.41 | 0.50 |       0.11 |
| pass_rush_drill | game_bend       |  42 | -0.17 | -0.45 to +0.14 | 0.28 |      -0.24 |
| body_control    | game_bend       |  38 |  0.11 | -0.22 to +0.42 | 0.51 |      -0.00 |
| combine_bend    | game_bend       |  42 |  0.00 | -0.30 to +0.31 | 0.98 |      -0.02 |
| combine_bend    | game_turn_speed |  42 |  0.10 | -0.21 to +0.39 | 0.53 |       0.00 |
| ten_yd_split_z  | getoff_speed    |  32 |  0.54 | +0.24 to +0.75 | 0.00 |       0.48 |
| forty_z         | getoff_speed    |  32 |  0.52 | +0.21 to +0.73 | 0.00 |       0.53 |
| getoff_speed    | game_turn_speed |  42 |  0.66 | +0.45 to +0.80 | 0.00 |       0.57 |
| getoff_speed    | game_bend       |  42 |  0.63 | +0.40 to +0.78 | 0.00 |       0.62 |


## Does the turn trait matter separately from get-off? (standardized betas, both in one model)

| outcome       | turn trait      |   β turn trait |   p turn |   β get-off |   p get-off |   n |
|:--------------|:----------------|---------------:|---------:|------------:|------------:|----:|
| peak_xp       | game_bend       |          0.487 |    0.007 |       0.262 |       0.129 |  30 |
| peak_xp       | game_turn_speed |          0.483 |    0.011 |       0.236 |       0.195 |  30 |
| pressure_rate | game_bend       |          0.226 |    0.210 |       0.463 |       0.014 |  30 |
| pressure_rate | game_turn_speed |          0.266 |    0.157 |       0.427 |       0.027 |  30 |


## Exploratory: Combine speed-in-arc features (28 tests, so expect ~1 p < 0.05 by chance)

| x                         | y               |   n |     r |    p |   spearman |
|:--------------------------|:----------------|----:|------:|-----:|-----------:|
| body_control_arc_speed    | game_turn_speed |  28 |  0.05 | 0.81 |      -0.01 |
| body_control_arc_speed    | game_bend       |  28 | -0.22 | 0.26 |      -0.28 |
| body_control_arc_speed    | getoff_speed    |  28 | -0.31 | 0.11 |      -0.40 |
| body_control_arc_speed    | peak_xp         |  28 | -0.16 | 0.41 |      -0.22 |
| pass_rush_drill_arc_speed | game_turn_speed |  30 |  0.14 | 0.46 |       0.13 |
| pass_rush_drill_arc_speed | game_bend       |  30 |  0.19 | 0.32 |       0.15 |
| pass_rush_drill_arc_speed | getoff_speed    |  30 |  0.18 | 0.35 |       0.05 |
| pass_rush_drill_arc_speed | peak_xp         |  30 |  0.26 | 0.16 |       0.21 |
| hoop_arc_speed            | game_turn_speed |  29 |  0.13 | 0.49 |       0.12 |
| hoop_arc_speed            | game_bend       |  29 |  0.13 | 0.50 |       0.13 |
| hoop_arc_speed            | getoff_speed    |  29 |  0.02 | 0.90 |      -0.01 |
| hoop_arc_speed            | peak_xp         |  29 |  0.24 | 0.20 |       0.20 |
| body_control_arc_min      | game_turn_speed |  28 | -0.20 | 0.30 |      -0.09 |
| body_control_arc_min      | game_bend       |  28 | -0.11 | 0.59 |      -0.00 |
| body_control_arc_min      | getoff_speed    |  28 | -0.35 | 0.06 |      -0.46 |
| body_control_arc_min      | peak_xp         |  28 | -0.02 | 0.94 |       0.11 |
| pass_rush_drill_arc_min   | game_turn_speed |  30 |  0.28 | 0.13 |       0.20 |
| pass_rush_drill_arc_min   | game_bend       |  30 |  0.31 | 0.09 |       0.28 |
| pass_rush_drill_arc_min   | getoff_speed    |  30 |  0.39 | 0.03 |       0.28 |
| pass_rush_drill_arc_min   | peak_xp         |  30 |  0.31 | 0.10 |       0.19 |
| hoop_arc_min              | game_turn_speed |  29 |  0.15 | 0.45 |       0.06 |
| hoop_arc_min              | game_bend       |  29 | -0.16 | 0.42 |      -0.11 |
| hoop_arc_min              | getoff_speed    |  29 |  0.02 | 0.93 |      -0.05 |
| hoop_arc_min              | peak_xp         |  29 | -0.09 | 0.66 |       0.05 |
| combine_arc_speed         | game_turn_speed |  30 |  0.23 | 0.22 |       0.13 |
| combine_arc_speed         | game_bend       |  30 |  0.09 | 0.63 |       0.04 |
| combine_arc_speed         | getoff_speed    |  30 |  0.09 | 0.62 |      -0.06 |
| combine_arc_speed         | peak_xp         |  30 |  0.27 | 0.15 |       0.18 |


Correlation with Combine weight: game_bend -0.34, game_turn_speed -0.36, getoff_speed -0.33, combine_bend -0.21
