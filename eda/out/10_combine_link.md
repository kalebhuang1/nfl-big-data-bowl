# Link B: Combine → games (edge rushers)

burst = 10-yd split with the sign flipped (higher = faster). β = standardized coefficient. CIs are bootstrap 95%.

## 1. Out of sample: draft pick vs Combine (leave one draft class out)

Cells = r between predicted and actual for players in the held-out draft class.

| predicting       |   n |   draft pick only |   Combine only |   pick + Combine |   burst β beyond pick |    p |
|:-----------------|----:|------------------:|---------------:|-----------------:|----------------------:|-----:|
| Edge Speed Score |  19 |              0.31 |           0.21 |             0.21 |                  0.48 | 0.04 |
| pressure rate    |  19 |              0.30 |           0.27 |             0.22 |                  0.33 | 0.21 |
| xP rise          |  19 |              0.52 |           0.37 |             0.37 |                  0.48 | 0.04 |


Draft pick vs 10-yd split across these players: r = 0.29 (n = 19; positive = faster players drafted earlier).

## 2. Mediation: does the 10-yd split reach pressure through game movement?

Standardized effects (per SD of 10-yd speed). total = the 10-yd split's overall link to the outcome; indirect = the part that runs through game movement; direct = what's left. Bootstrap 95% CIs (players resampled). Get-off and sustained speed are adjusted for down and distance; weight is controlled.

### 10-yd split → get-off → sustained speed → pressure rate

|                               |   estimate | 95% CI         |   share of total |   n |
|:------------------------------|-----------:|:---------------|-----------------:|----:|
| total                         |       0.42 | +0.08 to +0.73 |             1.00 |  21 |
| direct                        |       0.13 | -0.34 to +0.65 |             0.30 |  21 |
| via get-off only              |       0.16 | -0.15 to +0.51 |             0.37 |  21 |
| via sustained speed only      |       0.10 | -0.06 to +0.47 |             0.24 |  21 |
| via get-off → sustained speed |       0.04 | -0.07 to +0.21 |             0.09 |  21 |
| indirect                      |       0.30 | -0.06 to +0.75 |             0.70 |  21 |


### Same path, ending in xP rise

|                               |   estimate | 95% CI         |   share of total |   n |
|:------------------------------|-----------:|:---------------|-----------------:|----:|
| total                         |       0.58 | +0.29 to +0.82 |             1.00 |  21 |
| direct                        |       0.19 | -0.14 to +0.55 |             0.33 |  21 |
| via get-off only              |       0.04 | -0.11 to +0.32 |             0.07 |  21 |
| via sustained speed only      |       0.25 | -0.03 to +0.54 |             0.44 |  21 |
| via get-off → sustained speed |       0.10 | -0.11 to +0.30 |             0.17 |  21 |
| indirect                      |       0.39 | +0.07 to +0.72 |             0.67 |  21 |

