# Bend workarounds

Players: 30 DE/OLB with ≥ 100 rushes. 198 combine × game tests in total, so about 10 would hit p < 0.05 by chance; |r| ≥ 0.36 is needed for p < 0.05 at n = 30.

## 1. Turning regimes: games vs. drills

| drill           |   frames |   median_radius_yd |   median_speed |   speed_p90 |   median_alat |
|:----------------|---------:|-------------------:|---------------:|------------:|--------------:|
| body_control    |  2693.00 |               3.36 |           3.16 |        5.37 |          3.45 |
| games           | 50021.00 |               7.03 |           3.98 |        5.17 |          2.36 |
| hoop            |  7033.00 |               2.68 |           3.48 |        4.57 |          4.63 |
| pass_rush_drill |  4290.00 |               5.15 |           4.39 |        5.99 |          3.85 |


## 2. New game metrics: reliability (split-half, Spearman-Brown)

|                       |   reliability |
|:----------------------|--------------:|
| alat_p95_all          |          0.83 |
| alat_p99_all          |          0.80 |
| turn_speed_all        |          0.89 |
| speed_in_R_band       |          0.91 |
| speed_in_R_band_p90   |          0.81 |
| speed_cost_of_turning |          0.56 |
| top_speed_2p5s        |          0.87 |


Correlations among game metrics:

|                       |   game_bend |   alat_p95_all |   game_turn_speed |   speed_in_R_band |   speed_cost_of_turning |   top_speed_2p5s |   getoff_speed |   peak_xp |   pressure_rate |
|:----------------------|------------:|---------------:|------------------:|------------------:|------------------------:|-----------------:|---------------:|----------:|----------------:|
| game_bend             |        1.00 |           0.92 |              0.71 |              0.77 |                    0.32 |             0.77 |           0.50 |      0.62 |            0.46 |
| alat_p95_all          |        0.92 |           1.00 |              0.74 |              0.86 |                    0.19 |             0.72 |           0.39 |      0.59 |            0.43 |
| game_turn_speed       |        0.71 |           0.74 |              1.00 |              0.92 |                    0.61 |             0.83 |           0.56 |      0.61 |            0.50 |
| speed_in_R_band       |        0.77 |           0.86 |              0.92 |              1.00 |                    0.41 |             0.76 |           0.54 |      0.60 |            0.52 |
| speed_cost_of_turning |        0.32 |           0.19 |              0.61 |              0.41 |                    1.00 |             0.60 |           0.38 |      0.28 |            0.31 |
| top_speed_2p5s        |        0.77 |           0.72 |              0.83 |              0.76 |                    0.60 |             1.00 |           0.45 |      0.62 |            0.43 |
| getoff_speed          |        0.50 |           0.39 |              0.56 |              0.54 |                    0.38 |             0.45 |           1.00 |      0.50 |            0.58 |
| peak_xp               |        0.62 |           0.59 |              0.61 |              0.60 |                    0.28 |             0.62 |           0.50 |      1.00 |            0.65 |
| pressure_rate         |        0.46 |           0.43 |              0.50 |              0.52 |                    0.31 |             0.43 |           0.58 |      0.65 |            1.00 |


## 3. Combine candidate × game target (Pearson r)

| combine                    |   game_bend |   game_turn_speed |   alat_p95_all |   speed_in_R_band |   speed_cost_of_turning |   top_speed_2p5s |   getoff_speed |   getoff_adj |   peak_xp |
|:---------------------------|------------:|------------------:|---------------:|------------------:|------------------------:|-----------------:|---------------:|-------------:|----------:|
| body_control:bend          |       -0.16 |              0.13 |          -0.15 |              0.02 |                    0.24 |             0.09 |           0.05 |         0.08 |     -0.33 |
| hoop:bend                  |        0.15 |              0.07 |           0.04 |             -0.07 |                   -0.05 |            -0.03 |           0.08 |         0.08 |      0.08 |
| pass_rush_drill:bend       |       -0.14 |             -0.11 |          -0.11 |             -0.08 |                   -0.19 |            -0.07 |          -0.04 |        -0.04 |     -0.06 |
| body_control:arc_speed     |       -0.22 |              0.05 |          -0.14 |             -0.08 |                    0.10 |             0.00 |          -0.31 |        -0.29 |     -0.16 |
| hoop:arc_speed             |        0.13 |              0.13 |           0.02 |              0.01 |                   -0.02 |             0.09 |           0.02 |         0.03 |      0.24 |
| pass_rush_drill:arc_speed  |        0.19 |              0.14 |           0.21 |              0.20 |                   -0.21 |            -0.01 |           0.18 |         0.17 |      0.26 |
| body_control:arc_min       |       -0.11 |             -0.20 |          -0.07 |             -0.19 |                   -0.22 |            -0.28 |          -0.35 |        -0.38 |     -0.02 |
| hoop:arc_min               |       -0.16 |              0.15 |          -0.08 |              0.12 |                    0.13 |             0.03 |           0.02 |         0.04 |     -0.09 |
| pass_rush_drill:arc_min    |        0.31 |              0.28 |           0.30 |              0.28 |                    0.19 |             0.19 |           0.39 |         0.40 |      0.31 |
| body_control:top_speed     |        0.03 |             -0.14 |          -0.10 |             -0.16 |                    0.30 |             0.04 |          -0.05 |        -0.08 |     -0.14 |
| hoop:top_speed             |        0.09 |              0.00 |          -0.11 |             -0.16 |                    0.29 |             0.18 |           0.17 |         0.17 |      0.20 |
| pass_rush_drill:top_speed  |       -0.08 |              0.02 |          -0.13 |             -0.03 |                    0.05 |             0.10 |          -0.09 |        -0.10 |      0.02 |
| body_control:speed_cost    |       -0.14 |              0.19 |           0.05 |              0.12 |                    0.07 |             0.02 |          -0.26 |        -0.23 |      0.16 |
| hoop:speed_cost            |        0.14 |             -0.06 |           0.08 |             -0.07 |                    0.07 |             0.16 |          -0.13 |        -0.10 |      0.18 |
| pass_rush_drill:speed_cost |        0.10 |             -0.18 |           0.04 |             -0.15 |                   -0.26 |            -0.12 |          -0.21 |        -0.21 |      0.10 |
| composite:bend             |       -0.07 |             -0.01 |          -0.11 |             -0.10 |                   -0.07 |            -0.03 |          -0.00 |         0.01 |     -0.13 |
| composite:arc_speed        |        0.09 |              0.23 |           0.07 |              0.14 |                    0.03 |             0.07 |           0.09 |         0.09 |      0.27 |
| composite:arc_min          |        0.02 |              0.11 |           0.05 |              0.08 |                    0.08 |            -0.07 |           0.05 |         0.04 |      0.20 |
| composite:top_speed        |        0.03 |             -0.01 |          -0.16 |             -0.13 |                    0.34 |             0.17 |           0.08 |         0.07 |      0.11 |
| composite:speed_cost       |        0.09 |             -0.00 |           0.11 |             -0.02 |                   -0.05 |             0.05 |          -0.25 |        -0.23 |      0.23 |
| ten_yd_split_z             |        0.65 |              0.44 |           0.43 |              0.41 |                    0.54 |             0.55 |           0.52 |         0.50 |      0.53 |
| forty_z                    |        0.41 |              0.35 |           0.18 |              0.27 |                    0.46 |             0.29 |           0.36 |         0.36 |      0.43 |


Strongest 15 pairs (r_wt_adj = both sides adjusted for Combine weight):

| combine                 | game                  |     r |    p |   n |   r_wt_adj |
|:------------------------|:----------------------|------:|-----:|----:|-----------:|
| ten_yd_split_z          | game_bend             |  0.65 | 0.00 |  21 |       0.61 |
| ten_yd_split_z          | top_speed_2p5s        |  0.55 | 0.01 |  21 |       0.51 |
| ten_yd_split_z          | speed_cost_of_turning |  0.54 | 0.01 |  21 |       0.48 |
| ten_yd_split_z          | peak_xp               |  0.53 | 0.01 |  21 |       0.57 |
| ten_yd_split_z          | getoff_speed          |  0.52 | 0.02 |  21 |       0.47 |
| ten_yd_split_z          | getoff_adj            |  0.50 | 0.02 |  21 |       0.45 |
| forty_z                 | speed_cost_of_turning |  0.46 | 0.04 |  21 |       0.45 |
| ten_yd_split_z          | game_turn_speed       |  0.44 | 0.04 |  21 |       0.37 |
| forty_z                 | peak_xp               |  0.43 | 0.05 |  21 |       0.44 |
| ten_yd_split_z          | alat_p95_all          |  0.43 | 0.05 |  21 |       0.40 |
| ten_yd_split_z          | speed_in_R_band       |  0.41 | 0.07 |  21 |       0.34 |
| forty_z                 | game_bend             |  0.41 | 0.07 |  21 |       0.38 |
| pass_rush_drill:arc_min | getoff_adj            |  0.40 | 0.03 |  30 |       0.36 |
| pass_rush_drill:arc_min | getoff_speed          |  0.39 | 0.03 |  30 |       0.35 |
| body_control:arc_min    | getoff_adj            | -0.38 | 0.05 |  28 |      -0.28 |

