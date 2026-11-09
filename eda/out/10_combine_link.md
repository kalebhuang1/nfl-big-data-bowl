# Link B, strengthened: Combine → games

DL with 50+ regular-season rushes. burst = 10-yd split with the sign flipped (higher = faster). β = standardized coefficient. CIs are bootstrap 95%.

## 1. 10-yd split → game get-off

| sample               |   n |    r | 95% CI        |   β controlling weight |    p |
|:---------------------|----:|-----:|:--------------|-----------------------:|-----:|
| edge                 |  29 | 0.41 | -0.04 to 0.74 |                   0.33 | 0.07 |
| interior             |  31 | 0.49 | 0.17 to 0.71  |                   0.56 | 0.02 |
| all DL               |  60 | 0.67 | 0.50 to 0.80  |                   0.39 | 0.03 |
| all DL, within group |  60 | 0.40 | 0.17 to 0.59  |                   0.39 | 0.03 |


## 2. Out of sample: draft pick vs Combine (leave one draft class out)

Cells = r between predicted and actual for players in the held-out draft class. Group (edge / interior) is included in every all-DL model.

| predicting               |   n |   position only |   draft pick only |   Combine only |   pick + Combine |   burst β beyond pick |    p |
|:-------------------------|----:|----------------:|------------------:|---------------:|-----------------:|----------------------:|-----:|
| game get-off (all DL)    |  51 |            0.57 |              0.69 |           0.68 |             0.75 |                  0.36 | 0.04 |
| pressure rate (all DL)   |  51 |            0.43 |              0.60 |           0.46 |             0.59 |                  0.27 | 0.20 |
| Edge Speed Score (edges) |  19 |          nan    |              0.31 |           0.21 |             0.21 |                  0.48 | 0.04 |
| xP rise (edges)          |  19 |          nan    |              0.52 |           0.37 |             0.37 |                  0.48 | 0.04 |


Draft pick vs 10-yd split across these players: r = 0.21 (n = 51; positive = faster players drafted earlier).

## 3. Mediation: does the 10-yd split reach pressure through game movement?

Standardized effects (per SD of 10-yd speed). total = the 10-yd split's overall link to the outcome; indirect = the part that runs through game movement; direct = what's left. Bootstrap 95% CIs (players resampled).

### All DL: 10-yd split → game get-off → pressure rate (controls weight, position group)

|          |   estimate | 95% CI         |   share of total |   n |
|:---------|-----------:|:---------------|-----------------:|----:|
| total    |       0.40 | +0.04 to +0.71 |             1.00 |  60 |
| direct   |       0.20 | -0.10 to +0.52 |             0.49 |  60 |
| indirect |       0.20 | -0.01 to +0.45 |             0.51 |  60 |


### Edges: 10-yd split → get-off → sustained speed (both adjusted for down and distance) → xP rise (controls weight)

|                               |   estimate | 95% CI         |   share of total |   n |
|:------------------------------|-----------:|:---------------|-----------------:|----:|
| total                         |       0.58 | +0.29 to +0.82 |             1.00 |  21 |
| direct                        |       0.19 | -0.15 to +0.54 |             0.33 |  21 |
| via get-off only              |       0.04 | -0.11 to +0.33 |             0.07 |  21 |
| via sustained speed only      |       0.25 | -0.02 to +0.53 |             0.44 |  21 |
| via get-off → sustained speed |       0.10 | -0.10 to +0.28 |             0.17 |  21 |
| indirect                      |       0.39 | +0.07 to +0.73 |             0.67 |  21 |

