## 3. Hoop geometry sanity check

![hoop paths](fig3a_hoop_paths.png)

**The hoop drill is a figure-8, not a single circle.** Players start near the left hoop, run a clockwise loop around the right hoop, cross back, run a counter-clockwise loop around the left hoop, then sprint out (peak speed is on that exit straight, not in the turns). A single circle fitted to all s > 2 frames is therefore a poor model; frames were instead split into lobes by the sign of the smoothed heading rate (|dψ/dt| > 60°/s, s > 2.0 yd/s) and a circle fitted to each lobe.

- Attempts with > 90° of fast turning (s > 2, |dψ/dt| > 60°/s) in **both** directions: 119 / 119

### Fitted radius and residual (yd)

|              |   count |   mean |   std |    min |    25% |    50% |    75% |    max |
|:-------------|--------:|-------:|------:|-------:|-------:|-------:|-------:|-------:|
| R_single     |  119.00 |   6.21 |  1.71 |   3.16 |   5.53 |   6.01 |   6.40 |  20.03 |
| rms_single   |  119.00 |   0.93 |  0.09 |   0.75 |   0.87 |   0.93 |   0.98 |   1.36 |
| R_cw         |  119.00 |   1.28 |  0.16 |   0.84 |   1.19 |   1.29 |   1.36 |   1.91 |
| rms_cw       |  119.00 |   0.06 |  0.03 |   0.02 |   0.04 |   0.05 |   0.07 |   0.14 |
| R_ccw        |  119.00 |   1.34 |  0.15 |   0.93 |   1.24 |   1.34 |   1.44 |   1.84 |
| rms_ccw      |  119.00 |   0.21 |  0.08 |   0.05 |   0.14 |   0.20 |   0.25 |   0.46 |
| turn_cw_deg  |  119.00 | 222.01 | 21.25 | 112.16 | 219.29 | 225.41 | 233.32 | 245.90 |
| turn_ccw_deg |  119.00 | 147.25 | 13.24 | 106.59 | 137.46 | 147.02 | 155.45 | 195.09 |
| vmin_cw      |  119.00 |   2.26 |  0.19 |   2.00 |   2.11 |   2.24 |   2.38 |   2.79 |
| vmin_ccw     |  119.00 |   3.17 |  0.40 |   2.01 |   3.05 |   3.24 |   3.41 |   3.75 |


- Coefficient of variation of R across attempts: cw 12.5%, ccw 11.4%. Pooled median lobe R = **1.31 yd**.

- Median fitted centres and radius by combine year (checks whether the course moved):

|   draft_year |   R_cw |   R_ccw |   xc_cw |   yc_cw |   xc_ccw |   yc_ccw |
|-------------:|-------:|--------:|--------:|--------:|---------:|---------:|
|         2023 |   1.26 |    1.26 |   51.96 |   28.11 |    46.69 |    28.09 |
|         2024 |   1.29 |    1.43 |   51.78 |   27.97 |    46.85 |    28.00 |
|         2025 |   1.29 |    1.36 |   51.78 |   28.05 |    46.64 |    28.11 |


![radius and agreement](fig3b_hoop_radius_alat.png)

### Lateral acceleration two ways

(a) s² / R (R fitted per attempt and lobe, lobe frames only); (a′) s² / pooled R; (b) s · dψ/dt with dir unwrapped and Savitzky-Golay smoothed (window 5, ~0.5 s); plus a position-only check |v×a|/|v| from smoothed x,y derivatives.

Frame-level, inside lobes (apex = frames turning at >= 80% of that lobe's peak rate):

| pair                                          |   pearson_r |   median_ratio |
|:----------------------------------------------|------------:|---------------:|
| (a) s²/R_fit vs (b) s·dψ/dt — all lobe frames |        0.11 |           0.72 |
| (a) vs (b) — apex frames only                 |        0.47 |           0.94 |
| (a) vs kinematic |v×a|/|v| — all lobe frames  |        0.05 |           0.73 |
| (b) vs kinematic — all lobe frames            |        0.91 |           1.00 |
| (b) vs NGS `a` column — apex frames           |        0.94 |           0.99 |


Median instantaneous radius s / |dψ/dt|: apex 1.41 yd vs entry/exit 2.31 yd (fitted circle 1.31 yd). Players do not run a constant-radius arc: the path is close to the fitted circle only at the apex, and is much straighter on entry/exit, which is also where they are fastest. s²/R_fit therefore overstates lateral acceleration on entry/exit, and those frames dominate its 90th percentile. The ccw lobe is also a worse circle (it is stitched from the start arc and the final arc; see rms_ccw), which inflates (a) further there.

Attempt-level 90th percentile:

| pair                     |   pearson_r |   spearman_rho |
|:-------------------------|------------:|---------------:|
| p90 (a) vs (b)           |        0.41 |           0.45 |
| p90 (a) apex-only vs (b) |        0.33 |           0.38 |
| p90 (a') fixed R vs (b)  |        0.62 |           0.62 |
| p90 (b) vs kinematic     |        0.89 |           0.86 |
| p90 (a) vs (a')          |        0.68 |           0.65 |


Distribution of attempt p90 (yd/s²):

|             |   count |   mean |   std |   min |   25% |   50% |   75% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| p90_a       |  119.00 |  11.41 |  1.66 |  7.96 | 10.22 | 11.53 | 12.43 | 15.65 |
| p90_a_core  |  119.00 |  10.01 |  1.86 |  6.17 |  8.73 | 10.10 | 11.14 | 15.00 |
| p90_a_fixed |  119.00 |  11.49 |  1.25 |  8.39 | 10.76 | 11.49 | 12.22 | 14.74 |
| p90_b       |  119.00 |   5.99 |  0.37 |  4.98 |  5.78 |  5.97 |  6.23 |  6.80 |
| p90_kin     |  119.00 |   6.20 |  0.41 |  5.05 |  5.96 |  6.21 |  6.47 |  7.20 |


### Combine-year effect

2023–24 combine positions are stored on a 1/30-yd (0.1 ft) grid; 2025 positions are full precision, which suggests the 2025 tracking was processed differently. Hoop metrics by year:

|          |   2023 |   2024 |   2025 |
|:---------|-------:|-------:|-------:|
| p90_b    |   6.13 |   6.08 |   5.81 |
| p90_kin  |   6.22 |   6.32 |   6.10 |
| p90_a    |  12.27 |  11.10 |  11.09 |
| vmin_cw  |   2.33 |   2.23 |   2.24 |
| vmin_ccw |   2.95 |   3.24 |   3.26 |
| R_cw     |   1.27 |   1.27 |   1.29 |


p90 (b) is 0.29 yd/s² lower in 2025, about one between-player SD (0.37). Standardise hoop metrics within draft year before pooling.

### Test-retest

| metric      |   n_players |   pearson_r | r_95ci        |   ICC(1,1) |   ICC(3,1) |   mean_abs_diff |
|:------------|------------:|------------:|:--------------|-----------:|-----------:|----------------:|
| p90_a       |          10 |        0.68 | [0.10, 0.92]  |       0.69 |       0.68 |            1.06 |
| p90_a_core  |          10 |        0.73 | [0.19, 0.93]  |       0.66 |       0.70 |            1.46 |
| p90_a_fixed |          10 |        0.67 | [0.07, 0.91]  |       0.67 |       0.66 |            0.79 |
| p90_b       |          10 |        0.74 | [0.20, 0.93]  |       0.57 |       0.71 |            0.25 |
| p90_kin     |          10 |        0.47 | [-0.23, 0.85] |       0.28 |       0.46 |            0.42 |
| vmean_cw    |          10 |        0.14 | [-0.54, 0.71] |       0.15 |       0.14 |            0.13 |
| vmean_ccw   |          10 |        0.60 | [-0.05, 0.89] |       0.62 |       0.60 |            0.14 |


Within-attempt split-half (p90 (b) in cw lobe vs ccw lobe, n = 119 attempts): r = 0.27 [0.10, 0.43], Spearman-Brown full-attempt reliability ≈ 0.43. Mean cw − ccw difference = -0.64 yd/s².

![retest](fig3c_hoop_retest.png)
