### 9.1 Hoop reliability from the figure-8

Each attempt was split into its clockwise loop (the right hoop: the longest run of frames turning clockwise faster than 45°/s) and its counter-clockwise loop (the longest counter-clockwise run after the crossover; the short counter-clockwise arc right after the start is not used). Both loops were found in 119 of 119 attempts. Values are averaged over attempts for the 109 players, z-scored within draft year and loop direction, then the clockwise value is correlated with the counter-clockwise value across players. Spearman-Brown steps that up to the reliability of a full attempt (both loops).

Loop shape (medians):

| loop   |   turn_deg |   loop_time |   entry_speed |   min_speed |   share_frames_below_3 |
|:-------|-----------:|------------:|--------------:|------------:|-----------------------:|
| ccw    |      95.28 |        1.10 |          4.12 |        3.49 |                   0.00 |
| cw     |     236.85 |        2.20 |          3.64 |        2.24 |                   0.74 |


**The two loops are not the same task.** The clockwise loop is a full turn at low speed; the counter-clockwise loop after the crossover is a shorter, faster arc that feeds the exit sprint (the rest of the left hoop is run while still accelerating from the start). So cw vs ccw is closer to a two-drill comparison than a true split-half, and will understate reliability. The last column adds the attempt-to-attempt retest of the clockwise loop for the players who ran the hoop twice.

**Speed floor:** a median 74% of clockwise-loop frames, including the apex, are below the outline's 3 yd/s floor. With that floor the clockwise p90 can still be computed for 94% of loops, but only from the entry and exit frames, so it no longer describes the turn. The hoop therefore uses a 2 yd/s floor.

Feature definitions: p90_alat = 90th percentile of s·|dψ/dt| over loop frames with s ≥ 2; speed_drop = entry speed − minimum speed; drop_per_100deg = speed_drop per 100° of heading change in the loop; loop_time = loop duration (s).

| feature         |   players |   r_cw_ccw |   spearman_brown | between_sd_pct_mean   |   cw_mean |   ccw_mean | retest_r_cw (n)   | flag               |
|:----------------|----------:|-----------:|-----------------:|:----------------------|----------:|-----------:|:------------------|:-------------------|
| p90_alat        |       109 |       0.32 |             0.48 | 6.3%                  |      5.96 |       6.66 | 0.62 (10)         | spread<10% rel<0.6 |
| mean_speed      |       109 |       0.05 |             0.09 | 5.2%                  |      2.80 |       3.98 | -0.13 (10)        | spread<10% rel<0.6 |
| speed_drop      |       109 |      -0.09 |            -0.20 | 17.8%                 |      1.41 |       0.64 | -0.10 (10)        | rel<0.6            |
| drop_per_100deg |       109 |      -0.05 |            -0.10 | 21.5%                 |      0.60 |       0.67 | -0.08 (10)        | rel<0.6            |
| loop_time       |       109 |       0.25 |             0.40 | 6.4%                  |      2.20 |       1.17 | 0.38 (10)         | spread<10% rel<0.6 |
| entry_speed     |       109 |       0.32 |             0.49 | 6.1%                  |      3.65 |       4.11 | -0.32 (10)        | spread<10% rel<0.6 |


![hoop loop reliability](fig9a_hoop_loop_reliability.png)
