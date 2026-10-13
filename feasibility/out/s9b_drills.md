### 9.2 Other combine drills

**Curved DL/LB drills.** For every attempt, the longest stretch of continuous turning in one direction faster than 45°/s at s ≥ 2 yd/s was found. A drill counts as curved if its median attempt turns at least 90° in one such stretch.

|                                                                    |   attempts |   players |   edge_players |   median_sustained_turn | share_attempts_turn90   | alat_computable   | curved   |
|:-------------------------------------------------------------------|-----------:|----------:|---------------:|------------------------:|:------------------------|:------------------|:---------|
| ('SKILL_DRILLS_DL', 'RUN_THE_HOOP_DRILL')                          |        119 |       109 |             62 |                   234.8 | 99.2%                   | 100.0%            | True     |
| ('SKILL_DRILLS_LB', 'WAVE_DRILL')                                  |          4 |         4 |              4 |                   233.8 | 100.0%                  | 100.0%            | True     |
| ('SKILL_DRILLS_DL', 'BACK_PEDAL_AND_REACT')                        |         58 |        55 |             53 |                   135.9 | 94.8%                   | 100.0%            | True     |
| ('SKILL_DRILLS_LB', 'BACK_PEDAL_AND_REACT')                        |          4 |         4 |              4 |                   132.2 | 100.0%                  | 100.0%            | True     |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FLAT_WHEEL')                 |         20 |        20 |             20 |                   112.2 | 55.0%                   | 95.0%             | True     |
| ('SKILL_DRILLS_DL', 'FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION') |        112 |       112 |             62 |                   105.0 | 64.3%                   | 99.1%             | True     |
| ('SKILL_DRILLS_DL', 'BODY_CONTROL_DRILL')                          |        113 |       111 |             60 |                    83.3 | 36.3%                   | 100.0%            | False    |
| ('SKILL_DRILLS_DL', 'PASS_RUSH_DRILL')                             |        217 |       114 |             62 |                    61.1 | 6.0%                    | 100.0%            | False    |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAKS')                           |        105 |        36 |             34 |                    58.8 | 10.5%                   | 83.8%             | False    |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_INSIDE')                     |         18 |        18 |             18 |                    56.5 | 44.4%                   | 100.0%            | False    |
| ('SKILL_DRILLS_LB', 'SHORT_ZONE_BREAKS')                           |         14 |         4 |              4 |                    48.8 | 14.3%                   | 100.0%            | False    |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FORWARD')                    |         20 |        20 |             20 |                    48.1 | 0.0%                    | 100.0%            | False    |
| ('SKILL_DRILLS_DL', 'FOUR_BAG_AGILITY_DRILL')                      |        112 |       112 |             60 |                    40.7 | 33.0%                   | 98.2%             | False    |
| ('SKILL_DRILLS_LB', 'PASS_RUSH_DRILL')                             |          8 |         4 |              4 |                    40.6 | 0.0%                    | 100.0%            | False    |
| ('SKILL_DRILLS_DL', 'RUN_AND_CLUB_DRILL')                          |        113 |       112 |             62 |                    34.1 | 0.9%                    | 99.1%             | False    |
| ('SKILL_DRILLS_LB', 'FOUR_BAG_SHUFFLE_DRILL')                      |          3 |         3 |              3 |                    27.7 | 33.3%                   | 100.0%            | False    |
| ('SKILL_DRILLS_LB', 'SHUFFLE_SPRINT_AND_COD_DRILL')                |          4 |         4 |              4 |                     9.6 | 0.0%                    | 50.0%             | False    |


Curved drills other than the hoop: `BACK_PEDAL_AND_REACT`, `FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION`, `SHORT_ZONE_BREAK_FLAT_WHEEL`, `BACK_PEDAL_AND_REACT`, `WAVE_DRILL`.

![curved drills](fig9b_curved_drills.png)

Visual check of the plots above:

- `BACK_PEDAL_AND_REACT` (DL) is a genuine arc: a U-turn of roughly 3 yd radius at about 4 yd/s, wider and faster than the hoop.

- `SHORT_ZONE_BREAK_FLAT_WHEEL` is a genuine large-radius wheel, but only 20 players ran it.

- `FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION` is mostly sharp direction changes plus a final break, so it is not a bend drill.

- The two LB drills have 4 players each.

Reliability of p90 lateral acceleration within each curved drill. This uses the first two attempts per player, z-scored within draft year. For comparison, the hoop row uses the same whole-attempt definition (turning frames at s ≥ 2 anywhere in the attempt), so it differs from the clockwise-loop value in 9.1.

| drill_type   | drill                                       |   players | draft_years    |   edge_players | attempts/player   |   retest_n |   retest_r |   ICC(1,1) | retest pairs turning same way   |
|:-------------|:--------------------------------------------|----------:|:---------------|---------------:|:------------------|-----------:|-----------:|-----------:|:--------------------------------|
| DL           | BACK_PEDAL_AND_REACT                        |        55 | 2023,2024,2025 |             53 | 1:52 · 2:3        |          3 |     nan    |     nan    | 33%                             |
| DL           | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION |       112 | 2023,2024,2025 |             62 | 1:112             |          0 |     nan    |     nan    | –                               |
| DL           | RUN_THE_HOOP_DRILL                          |       109 | 2023,2024,2025 |             62 | 1:99 · 2:10       |         10 |       0.40 |       0.23 | 10%                             |
| DL           | SHORT_ZONE_BREAK_FLAT_WHEEL                 |        20 | 2025           |             20 | 1:20              |          0 |     nan    |     nan    | –                               |
| LB           | BACK_PEDAL_AND_REACT                        |         4 | 2023           |              4 | 1:4               |          0 |     nan    |     nan    | –                               |
| LB           | WAVE_DRILL                                  |         4 | 2023           |              4 | 1:4               |          0 |     nan    |     nan    | –                               |


Apart from the hoop (10 repeaters) and the DL back-pedal drill (3), every curved drill was run once per player, so reliability cannot be estimated for them. The hoop's "same way" share is low because this generic definition picks whichever single-direction stretch is longest. The hoop's 2 yd/s floor sometimes splits the slow clockwise apex, so that stretch is not always the clockwise loop.

**40-yard dash get-off.** The tracked 40 starts with the player already moving (first-frame speed median 0.63 yd/s), so the start is anchored at the interpolated moment speed reaches 1 yd/s. Get-off = distance covered and speed in the next 0.5 s, and peak acceleration in that window (from smoothed speed, and from the NGS `a` column).

|                                                                          | value   |
|:-------------------------------------------------------------------------|:--------|
| DE/OLB in cohort                                                         | 66      |
| DE/OLB with 40 tracking                                                  | 52      |
| DE/OLB with 2+ tracked 40s                                               | 46      |
| DE/OLB with official ten_yd_split                                        | 53      |
| 40 attempts (all) whose first frame is already ≥ 1 yd/s (onset not seen) | 6.9%    |


| group         | metric     |   players_with_metric |   mean | between_sd_pct_mean   |   retest_n |   retest_r |   ICC(1,1) |
|:--------------|:-----------|----------------------:|-------:|:----------------------|-----------:|-----------:|-----------:|
| DE/OLB        | dist_0p5   |                    52 |   1.09 | 10.6%                 |         42 |       0.39 |       0.39 |
| DE/OLB        | speed_0p5  |                    52 |   3.46 | 11.4%                 |         42 |       0.46 |       0.46 |
| DE/OLB        | peak_accel |                    52 |   5.50 | 13.3%                 |         42 |       0.49 |       0.49 |
| DE/OLB        | peak_a_col |                    52 |   5.42 | 12.2%                 |         42 |       0.53 |       0.53 |
| all positions | dist_0p5   |                   413 |   1.08 | 11.6%                 |        325 |       0.37 |       0.37 |
| all positions | speed_0p5  |                   413 |   3.39 | 12.3%                 |        325 |       0.41 |       0.41 |
| all positions | peak_accel |                   413 |   5.42 | 15.6%                 |        325 |       0.48 |       0.48 |
| all positions | peak_a_col |                   413 |   5.30 | 14.4%                 |        325 |       0.52 |       0.52 |

