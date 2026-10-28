# Ghost QB v1

Targets: 376 sack spots + 2231 pressure spots (all tracked DL, regular season). Inputs are pre-snap / snap-time only, plus time since snap. Nested leave-one-season-out throughout.

## 1. Where is the QB? Error on held-out sacks (yd)

Pressure spots are pushed c yd along the rusher's direction of travel before training. The fixed spot is the current rule (7.25 yd deep, 3.7 yd inside the rusher), refit on the other seasons.

|   shift_c |   ghost depth MAE |   ghost side MAE |   fixed-spot depth MAE |   fixed-spot side MAE |
|----------:|------------------:|-----------------:|-----------------------:|----------------------:|
|      0.00 |              2.89 |             4.51 |                   2.91 |                  4.84 |
|      1.00 |              2.84 |             4.43 |                 nan    |                nan    |
|      2.00 |              2.84 |             4.38 |                 nan    |                nan    |


Chosen c = 2 yd.

By season:

|   shift_c |   season |   sacks |   ghost depth MAE |   ghost side MAE |   fixed-spot depth MAE |   fixed-spot side MAE |
|----------:|---------:|--------:|------------------:|-----------------:|-----------------------:|----------------------:|
|      0.00 |  2023.00 |   53.00 |              2.87 |             4.82 |                   2.86 |                  4.76 |
|      0.00 |  2024.00 |  117.00 |              2.67 |             3.80 |                   2.75 |                  4.33 |
|      0.00 |  2025.00 |  206.00 |              3.12 |             4.92 |                   3.11 |                  5.43 |
|      1.00 |  2023.00 |   53.00 |              2.76 |             4.79 |                 nan    |                nan    |
|      1.00 |  2024.00 |  117.00 |              2.66 |             3.65 |                 nan    |                nan    |
|      1.00 |  2025.00 |  206.00 |              3.10 |             4.85 |                 nan    |                nan    |
|      2.00 |  2023.00 |   53.00 |              2.71 |             4.79 |                 nan    |                nan    |
|      2.00 |  2024.00 |  117.00 |              2.68 |             3.55 |                 nan    |                nan    |
|      2.00 |  2025.00 |  206.00 |              3.12 |             4.80 |                 nan    |                nan    |


## 2. Expected pressure with each QB location (held-out seasons)

| model                         |   2023 |   2024 |   2025 |   mean |
|:------------------------------|-------:|-------:|-------:|-------:|
| fixed spot (current)          |  0.841 |  0.838 |  0.832 |  0.837 |
| fixed spot + pre-snap context |  0.834 |  0.838 |  0.822 |  0.831 |
| ghost QB                      |  0.849 |  0.844 |  0.836 |  0.843 |
| ghost QB + STRAIN features    |  0.851 |  0.847 |  0.839 |  0.846 |


Brier:

| model                         |   2023 |   2024 |   2025 |
|:------------------------------|-------:|-------:|-------:|
| fixed spot (current)          | 0.0394 | 0.0441 | 0.0412 |
| fixed spot + pre-snap context | 0.0405 | 0.0447 | 0.0424 |
| ghost QB                      | 0.0393 | 0.0439 | 0.0409 |
| ghost QB + STRAIN features    | 0.0392 | 0.0437 | 0.0410 |


Separation:

| model                         |   median peak xP, pressure rushes |   median peak xP, other rushes |   median xP 0.1 s before pressure |
|:------------------------------|----------------------------------:|-------------------------------:|----------------------------------:|
| fixed spot (current)          |                             0.251 |                          0.089 |                             0.194 |
| fixed spot + pre-snap context |                             0.202 |                          0.062 |                             0.154 |
| ghost QB                      |                             0.265 |                          0.090 |                             0.199 |
| ghost QB + STRAIN features    |                             0.282 |                          0.096 |                             0.199 |


## Ghost QB inputs by importance (share of gain)

|                    |   gd |   gy |
|:-------------------|-----:|-----:|
| dl_max_y           | 0.07 | 0.24 |
| dl_min_y           | 0.08 | 0.14 |
| ol_min_y           | 0.07 | 0.11 |
| r_y0               | 0.07 | 0.10 |
| t                  | 0.21 | 0.10 |
| r_off_mid          | 0.02 | 0.07 |
| ol_max_y           | 0.06 | 0.05 |
| ol_mean_y          | 0.05 | 0.05 |
| r_d0               | 0.12 | 0.04 |
| to_goal            | 0.08 | 0.03 |
| yards_to_go        | 0.03 | 0.02 |
| te_y               | 0.03 | 0.02 |
| down               | 0.04 | 0.01 |
| ol_n               | 0.01 | 0.01 |
| offense_formation  | 0.01 | 0.01 |
| c_y                | 0.02 | 0.00 |
| receiver_alignment | 0.01 | 0.00 |
| dl_n               | 0.01 | 0.00 |

