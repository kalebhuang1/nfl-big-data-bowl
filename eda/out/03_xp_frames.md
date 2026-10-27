# Frame-level expected pressure with a pocket proxy

Frames: 343,158 from 13,963 rushes; label = pressure within the next 1 s (4.8% of frames). Inputs: dist_p, close_p, aim_err, d, inside, s, t. 5-fold CV grouped by game.

- **Out-of-fold AUC 0.839**, Brier 0.0417 (base rate Brier 0.0461).
- Single-variable AUCs: dist_p 0.763, close_p 0.517, t 0.673

Calibration (deciles of xP):

| bin                     |   mean_xp |   observed |    frames |
|:------------------------|----------:|-----------:|----------:|
| (-0.00099182, 0.000317] |     0.000 |      0.000 | 34316.000 |
| (0.000317, 0.00154]     |     0.001 |      0.001 | 34316.000 |
| (0.00154, 0.00487]      |     0.003 |      0.005 | 34316.000 |
| (0.00487, 0.00982]      |     0.007 |      0.008 | 34315.000 |
| (0.00982, 0.0177]       |     0.013 |      0.016 | 34316.000 |
| (0.0177, 0.03]          |     0.024 |      0.026 | 34316.000 |
| (0.03, 0.0483]          |     0.038 |      0.041 | 34315.000 |
| (0.0483, 0.0804]        |     0.063 |      0.064 | 34316.000 |
| (0.0804, 0.144]         |     0.108 |      0.109 | 34316.000 |
| (0.144, 0.833]          |     0.225 |      0.214 | 34316.000 |


Mean xP by time before the pressure (pressure snaps) vs time before the rush ends (no-pressure snaps):

|       |   pressure snaps |   no-pressure snaps |
|------:|-----------------:|--------------------:|
| 3.000 |            0.025 |               0.026 |
| 2.000 |            0.027 |               0.025 |
| 1.500 |            0.041 |               0.030 |
| 1.000 |            0.081 |               0.044 |
| 0.500 |            0.151 |               0.063 |
| 0.100 |            0.200 |               0.076 |


## Does turning inside raise xP?

Windows of 0.5 s that start past the LOS at ≥ 3 yd/s (31,829). Turning = mean lateral acceleration (yd/s², + = toward the inside) over the window. Δ xP = xP 0.5 s later minus xP now, in percentage points.

| turn_bin   |   windows |   mean_dxp_pp |   start_xp |
|:-----------|----------:|--------------:|-----------:|
| away (<0)  |   9802.00 |          2.13 |       0.06 |
| 0–1        |   7384.00 |          2.62 |       0.04 |
| 1–2        |   6941.00 |          3.41 |       0.05 |
| 2–3        |   4017.00 |          3.84 |       0.06 |
| 3+         |   3685.00 |          3.13 |       0.08 |


Regression of Δ xP on turning (SEs clustered by game):

|                               |   Δ xP (pp) per SD of turning | 95% CI         |     p |
|:------------------------------|------------------------------:|:---------------|------:|
| turning only                  |                         0.420 | +0.33 to +0.51 | 0.000 |
| + starting xP                 |                         0.451 | +0.35 to +0.55 | 0.000 |
| + starting xP + speed + state |                        -0.022 | -0.12 to +0.07 | 0.647 |
| + player FE                   |                        -0.021 | -0.12 to +0.07 | 0.671 |

