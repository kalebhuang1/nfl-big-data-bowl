# Link A, snap level: turning and pressure

r = correlation with pressure (0/1). r_within = same after removing each player's average (so it compares a rusher's own good and bad snaps). pp_per_SD = change in pressure probability (percentage points) per 1 SD of the feature, from a linear model with player fixed effects + down, distance and play action, SEs clustered by player. AUC 0.5 = no signal (below 0.5 = higher values mean *less* pressure).

## A. Naive: features over the whole rush (circular)

Uses frames up to the pressure itself, so it is inflated by construction.

| feature                              |   snaps |   pressure |      r |   r_within |   AUC |   pp_per_SD | pp_95        |     p |
|:-------------------------------------|--------:|-----------:|-------:|-----------:|------:|------------:|:-------------|------:|
| bend: 90th pct lateral accel (yd/s²) |   12741 |      0.132 |  0.144 |      0.139 | 0.616 |       4.744 | +4.0 to +5.5 | 0.000 |
| turn tightness: 90th pct curvature   |    7856 |      0.160 |  0.007 |      0.011 | 0.503 |       0.478 | -0.3 to +1.3 | 0.237 |
| speed through the turn               |    7856 |      0.160 |  0.149 |      0.140 | 0.606 |       5.154 | +4.4 to +5.9 | 0.000 |
| speed lost into the tightest point   |    7856 |      0.160 | -0.018 |     -0.019 | 0.479 |      -0.719 | -1.5 to +0.0 | 0.057 |
| degrees turned inside                |    7856 |      0.160 |  0.046 |      0.043 | 0.556 |       1.602 | +0.7 to +2.5 | 0.001 |
| distance to pocket proxy at T        |   13966 |      0.121 | -0.134 |     -0.125 | 0.322 |      -4.331 | -5.4 to -3.2 | 0.000 |
| closing speed toward pocket at T     |   13966 |      0.121 | -0.069 |     -0.067 | 0.448 |      -2.054 | -3.1 to -1.0 | 0.000 |
| depth past LOS at T                  |   13966 |      0.121 |  0.168 |      0.160 | 0.662 |       5.218 | +4.6 to +5.9 | 0.000 |
| heading error vs pocket at T (deg)   |   13966 |      0.121 |  0.099 |      0.096 | 0.584 |       2.997 | +2.1 to +3.8 | 0.000 |


## B. Landmark T = 1.5 s (features from [0, 1.5], pressure after 1.5 s)

13,298 rushes alive at 1.5 s; 12.5% end in pressure.

| feature                              |   snaps |   pressure |      r |   r_within |   AUC |   pp_per_SD | pp_95        |     p |
|:-------------------------------------|--------:|-----------:|-------:|-----------:|------:|------------:|:-------------|------:|
| bend: 90th pct lateral accel (yd/s²) |   10920 |      0.136 |  0.093 |      0.081 | 0.578 |       2.924 | +2.2 to +3.6 | 0.000 |
| turn tightness: 90th pct curvature   |    3468 |      0.168 | -0.052 |     -0.046 | 0.453 |      -1.795 | -3.4 to -0.2 | 0.025 |
| speed through the turn               |    3468 |      0.168 |  0.122 |      0.113 | 0.582 |       4.501 | +3.3 to +5.7 | 0.000 |
| speed lost into the tightest point   |    3468 |      0.168 | -0.064 |     -0.062 | 0.456 |      -2.193 | -3.1 to -1.3 | 0.000 |
| degrees turned inside                |    3468 |      0.168 | -0.020 |     -0.022 | 0.486 |      -0.858 | -2.3 to +0.6 | 0.252 |
| distance to pocket proxy at T        |   13298 |      0.125 | -0.141 |     -0.123 | 0.381 |      -5.396 | -6.1 to -4.7 | 0.000 |
| closing speed toward pocket at T     |   13298 |      0.125 |  0.164 |      0.154 | 0.641 |       6.533 | +5.6 to +7.5 | 0.000 |
| depth past LOS at T                  |   13298 |      0.125 |  0.098 |      0.082 | 0.584 |       3.282 | +2.6 to +4.0 | 0.000 |
| heading error vs pocket at T (deg)   |   13298 |      0.125 | -0.105 |     -0.097 | 0.417 |      -3.473 | -4.1 to -2.9 | 0.000 |
| get-off: speed at 0.5 s              |   13298 |      0.125 |  0.089 |      0.073 | 0.575 |       2.587 | +2.1 to +3.1 | 0.000 |
| get-off: player_get_off (s)          |   13298 |      0.125 | -0.075 |     -0.057 | 0.431 |      -2.108 | -2.7 to -1.5 | 0.000 |


## B. Landmark T = 2.0 s (features from [0, 2.0], pressure after 2.0 s)

11,213 rushes alive at 2.0 s; 13.3% end in pressure.

| feature                              |   snaps |   pressure |      r |   r_within |   AUC |   pp_per_SD | pp_95        |     p |
|:-------------------------------------|--------:|-----------:|-------:|-----------:|------:|------------:|:-------------|------:|
| bend: 90th pct lateral accel (yd/s²) |    9690 |      0.143 |  0.102 |      0.092 | 0.582 |       3.366 | +2.7 to +4.0 | 0.000 |
| turn tightness: 90th pct curvature   |    5061 |      0.171 | -0.022 |     -0.017 | 0.487 |      -0.595 | -1.7 to +0.5 | 0.292 |
| speed through the turn               |    5061 |      0.171 |  0.102 |      0.092 | 0.579 |       3.501 | +2.4 to +4.6 | 0.000 |
| speed lost into the tightest point   |    5061 |      0.171 | -0.015 |     -0.017 | 0.485 |      -0.560 | -1.4 to +0.3 | 0.209 |
| degrees turned inside                |    5061 |      0.171 |  0.027 |      0.022 | 0.531 |       0.837 | -0.6 to +2.2 | 0.243 |
| distance to pocket proxy at T        |   11213 |      0.133 | -0.164 |     -0.148 | 0.360 |      -6.647 | -7.6 to -5.7 | 0.000 |
| closing speed toward pocket at T     |   11213 |      0.133 |  0.138 |      0.135 | 0.637 |       4.770 | +4.2 to +5.4 | 0.000 |
| depth past LOS at T                  |   11213 |      0.133 |  0.113 |      0.098 | 0.596 |       3.862 | +2.9 to +4.8 | 0.000 |
| heading error vs pocket at T (deg)   |   11213 |      0.133 | -0.062 |     -0.060 | 0.450 |      -2.073 | -2.6 to -1.5 | 0.000 |
| get-off: speed at 0.5 s              |   11213 |      0.133 |  0.088 |      0.071 | 0.572 |       2.463 | +1.9 to +3.0 | 0.000 |
| get-off: player_get_off (s)          |   11213 |      0.133 | -0.074 |     -0.056 | 0.432 |      -1.934 | -2.6 to -1.3 | 0.000 |


## B. Landmark T = 2.5 s (features from [0, 2.5], pressure after 2.5 s)

7,785 rushes alive at 2.5 s; 13.1% end in pressure.

| feature                              |   snaps |   pressure |      r |   r_within |   AUC |   pp_per_SD | pp_95        |     p |
|:-------------------------------------|--------:|-----------:|-------:|-----------:|------:|------------:|:-------------|------:|
| bend: 90th pct lateral accel (yd/s²) |    6917 |      0.141 |  0.086 |      0.080 | 0.571 |       2.777 | +1.8 to +3.7 | 0.000 |
| turn tightness: 90th pct curvature   |    4071 |      0.166 |  0.011 |      0.011 | 0.512 |       0.471 | -0.6 to +1.6 | 0.398 |
| speed through the turn               |    4071 |      0.166 |  0.052 |      0.043 | 0.545 |       1.584 | +0.2 to +2.9 | 0.021 |
| speed lost into the tightest point   |    4071 |      0.166 |  0.030 |      0.031 | 0.513 |       1.089 | -0.3 to +2.4 | 0.114 |
| degrees turned inside                |    4071 |      0.166 |  0.026 |      0.020 | 0.519 |       0.796 | -0.4 to +2.0 | 0.198 |
| distance to pocket proxy at T        |    7785 |      0.131 | -0.157 |     -0.146 | 0.361 |      -5.852 | -6.8 to -4.9 | 0.000 |
| closing speed toward pocket at T     |    7785 |      0.131 |  0.013 |      0.018 | 0.528 |       0.830 | -0.2 to +1.8 | 0.110 |
| depth past LOS at T                  |    7785 |      0.131 |  0.111 |      0.099 | 0.596 |       3.498 | +2.6 to +4.4 | 0.000 |
| heading error vs pocket at T (deg)   |    7785 |      0.131 |  0.016 |      0.011 | 0.508 |       0.231 | -0.6 to +1.0 | 0.570 |
| get-off: speed at 0.5 s              |    7785 |      0.131 |  0.061 |      0.048 | 0.554 |       1.437 | +0.7 to +2.2 | 0.000 |
| get-off: player_get_off (s)          |    7785 |      0.131 | -0.056 |     -0.041 | 0.448 |      -1.097 | -1.7 to -0.5 | 0.000 |


## C. Tight turn without losing speed (T = 2.0 s)

Pressure rate by whether a ≥ 0.3 s inside turn (≥ 20°/s at ≥ 3 yd/s past the LOS) happened by T:

| turned   |    snaps |   pressure |
|:---------|---------:|-----------:|
| False    | 6152.000 |      0.102 |
| True     | 5061.000 |      0.171 |


Among rushes with a turn: pressure rate after T, by turn tightness × speed lost (terciles):

| tightness   |   kept most |   mid |   lost most |
|:------------|------------:|------:|------------:|
| wide        |       0.193 | 0.175 |       0.159 |
| mid         |       0.156 | 0.201 |       0.154 |
| tight       |       0.195 | 0.121 |       0.175 |


Snaps per cell:

| tightness   |   kept most |   mid |   lost most |
|:------------|------------:|------:|------------:|
| wide        |         615 |   663 |         409 |
| mid         |         591 |   536 |         560 |
| tight       |         481 |   488 |         718 |


Linear probability model, turn snaps only, player FE + controls (pp = percentage points per SD):

|                        |     pp |     p |
|:-----------------------|-------:|------:|
| tightness (per SD)     | -0.566 | 0.370 |
| speed lost (per SD)    | -0.567 | 0.276 |
| tightness × speed lost |  0.473 | 0.226 |


## D. Are get-off and bend separate on a snap?

Spearman correlations among snap features (alive at 2.0 s):

|                  |   speed_0p5 |   player_get_off |   L2.0_bend_p90 |   L2.0_tight_kappa |   L2.0_turn_speed |   L2.0_dist_p |
|:-----------------|------------:|-----------------:|----------------:|-------------------:|------------------:|--------------:|
| speed_0p5        |        1.00 |            -0.80 |            0.19 |              -0.09 |              0.22 |         -0.64 |
| player_get_off   |       -0.80 |             1.00 |           -0.26 |               0.13 |             -0.25 |          0.70 |
| L2.0_bend_p90    |        0.19 |            -0.26 |            1.00 |               0.58 |              0.27 |         -0.22 |
| L2.0_tight_kappa |       -0.09 |             0.13 |            0.58 |               1.00 |             -0.52 |          0.39 |
| L2.0_turn_speed  |        0.22 |            -0.25 |            0.27 |              -0.52 |              1.00 |         -0.53 |
| L2.0_dist_p      |       -0.64 |             0.70 |           -0.22 |               0.39 |             -0.53 |          1.00 |


## E. Sustained speed (T = 2.0 s)

Same model as B. Turn speed exists only on rushes where the rusher reached the corner; sustained speed uses every rush alive at 2.0 s.

| feature                                       |   snaps |   pressure |     r |   r_within |   AUC |   pp_per_SD | pp_95        |     p |
|:----------------------------------------------|--------:|-----------:|------:|-----------:|------:|------------:|:-------------|------:|
| sustained speed (0.5-2.0 s), every rush       |   11211 |      0.133 | 0.143 |      0.131 | 0.624 |       5.333 | +4.4 to +6.2 | 0.000 |
| sustained speed, rushes with no turn by 2.0 s |    6150 |      0.102 | 0.100 |      0.095 | 0.593 |       3.777 | +2.8 to +4.8 | 0.000 |
| get-off (speed at 0.5 s), every rush          |   11213 |      0.133 | 0.088 |      0.071 | 0.572 |       2.463 | +1.9 to +3.0 | 0.000 |
| turn speed, rushes with a turn only           |    5061 |      0.171 | 0.102 |      0.092 | 0.579 |       3.501 | +2.4 to +4.6 | 0.000 |

