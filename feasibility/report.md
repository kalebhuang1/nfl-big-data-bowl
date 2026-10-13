# Feasibility report: Combine hoop bend → game bend → pressure

NFL Big Data Bowl 2027. Data: the 9 competition CSVs in `nfl-big-data-bowl-2027/` (untouched). Every number below is
produced by `feasibility/scripts/` (run `00_cache.py` first, which streams the CSVs into typed parquet in `cache/`,
then `01`–`08`, then `09_build_report.py`). No models are fitted.

**Contents:** 1 Schema · 2 Combine drill coverage · 3 Hoop geometry · 4 Game pass-rush snaps · 5 Opponent visibility ·
6 Key table · 7 Example trajectories · 8 Extra: game-bend stability · Summary


## 1. Schema check

Actual column names and dtypes (pyarrow-inferred from the raw CSVs, `NA` read as null; click to expand):

<details><summary>combine_results.csv — 510 rows, 18 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `draft_year` | int64 |
| 2 | `nfl_id` | int64 |
| 3 | `combine_position` | string |
| 4 | `combine_height` | double |
| 5 | `combine_weight` | int64 |
| 6 | `hand_size` | double |
| 7 | `arm_length` | double |
| 8 | `wing_span` | double |
| 9 | `ten_yd_split` | double |
| 10 | `forty` | double |
| 11 | `vertical` | double |
| 12 | `broad_jump` | int64 |
| 13 | `three_cone` | double |
| 14 | `short_shuttle` | double |
| 15 | `bench_reps` | int64 |
| 16 | `ngs_athleticism_score` | int64 |
| 17 | `ngs_college_production_score` | int64 |
| 18 | `ngs_final_score` | int64 |

</details>

<details><summary>combine_tracking.csv — 463,189 rows, 14 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `draft_year` | int64 |
| 2 | `event_id` | string |
| 3 | `nfl_id` | int64 |
| 4 | `entity_type` | string |
| 5 | `time` | string |
| 6 | `drill_type` | string |
| 7 | `drill_name` | string |
| 8 | `attempt` | int64 |
| 9 | `x` | double |
| 10 | `y` | double |
| 11 | `s` | double |
| 12 | `a` | double |
| 13 | `dis` | double |
| 14 | `dir` | double |

</details>

<details><summary>game_tracking_2023.csv — 3,665,443 rows, 12 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `play_id` | int64 |
| 3 | `nfl_id` | int64 |
| 4 | `time` | string |
| 5 | `x` | double |
| 6 | `y` | double |
| 7 | `s` | double |
| 8 | `a` | double |
| 9 | `dis` | double |
| 10 | `o` | double |
| 11 | `dir` | double |
| 12 | `event` | string |

</details>

<details><summary>game_tracking_2024.csv — 7,827,944 rows, 12 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `play_id` | int64 |
| 3 | `nfl_id` | int64 |
| 4 | `time` | string |
| 5 | `x` | double |
| 6 | `y` | double |
| 7 | `s` | double |
| 8 | `a` | double |
| 9 | `dis` | double |
| 10 | `o` | double |
| 11 | `dir` | double |
| 12 | `event` | string |

</details>

<details><summary>game_tracking_2025.csv — 11,160,903 rows, 12 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `play_id` | int64 |
| 3 | `nfl_id` | int64 |
| 4 | `time` | string |
| 5 | `x` | double |
| 6 | `y` | double |
| 7 | `s` | double |
| 8 | `a` | double |
| 9 | `dis` | double |
| 10 | `o` | double |
| 11 | `dir` | double |
| 12 | `event` | string |

</details>

<details><summary>games.csv — 1,002 rows, 7 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `game_key` | int64 |
| 3 | `season` | int64 |
| 4 | `season_type` | string |
| 5 | `week` | int64 |
| 6 | `home_team_abbr` | string |
| 7 | `visitor_team_abbr` | string |

</details>

<details><summary>player_career_successes.csv — 510 rows, 9 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `nfl_id` | int64 |
| 2 | `career_offensive_snaps` | int64 |
| 3 | `career_defensive_snaps` | int64 |
| 4 | `career_special_teams_snaps` | int64 |
| 5 | `career_games_active` | int64 |
| 6 | `career_games_started` | int64 |
| 7 | `ap_all_pro_1st_team` | int64 |
| 8 | `ap_all_pro_2nd_team` | int64 |
| 9 | `pro_bowl_original_ballot` | int64 |

</details>

<details><summary>player_play.csv — 314,197 rows, 64 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `play_id` | int64 |
| 3 | `team_abbr` | string |
| 4 | `nfl_id` | int64 |
| 5 | `lined_up_position` | string |
| 6 | `play_description` | string |
| 7 | `quarter` | int64 |
| 8 | `down` | int64 |
| 9 | `yards_to_go` | int64 |
| 10 | `possession_team` | string |
| 11 | `yardline_side` | string |
| 12 | `yardline_number` | int64 |
| 13 | `game_clock` | string |
| 14 | `pre_snap_home_score` | int64 |
| 15 | `pre_snap_visitor_score` | int64 |
| 16 | `play_direction` | string |
| 17 | `pre_snap_home_team_win_probability` | double |
| 18 | `pre_snap_visitor_team_win_probability` | double |
| 19 | `home_team_win_probability_added` | double |
| 20 | `visitor_team_win_probility_added` | double |
| 21 | `expected_points_added` | double |
| 22 | `expected_points` | double |
| 23 | `offense_formation` | string |
| 24 | `receiver_alignment` | string |
| 25 | `pass_result` | string |
| 26 | `pass_length` | double |
| 27 | `play_nullified_by_penalty` | string |
| 28 | `penalty_yards` | double |
| 29 | `pre_penalty_yards_gained` | int64 |
| 30 | `yards_gained` | int64 |
| 31 | `team_coverage_man_zone` | string |
| 32 | `team_coverage_type` | string |
| 33 | `in_motion_at_ball_snap` | bool |
| 34 | `target` | bool |
| 35 | `rec_yards` | double |
| 36 | `rush_yards` | double |
| 37 | `yards_after_catch` | double |
| 38 | `fumble` | int64 |
| 39 | `fumble_lost` | int64 |
| 40 | `route_ran` | string |
| 41 | `separation_at_pass_forward` | double |
| 42 | `cushion` | double |
| 43 | `expected_yards_after_catch` | double |
| 44 | `dropback_duration` | double |
| 45 | `extended_sack_allowed` | double |
| 46 | `pass_rushers_encountered` | int64 |
| 47 | `peak_pressure_probability_allowed` | double |
| 48 | `pressure_allowed` | bool |
| 49 | `sack_allowed` | double |
| 50 | `time_to_pressure_allowed` | double |
| 51 | `quick_pressure` | bool |
| 52 | `unblocked_pressure` | bool |
| 53 | `blitzing` | bool |
| 54 | `player_get_off` | double |
| 55 | `sack` | double |
| 56 | `tackle` | int64 |
| 57 | `assist` | int64 |
| 58 | `caused_forced_fumble` | int64 |
| 59 | `recovered_fumble` | bool |
| 60 | `tackle_for_loss` | bool |
| 61 | `time_to_pressure` | double |
| 62 | `time_to_qb_hurry` | double |
| 63 | `coverage_assignment` | string |
| 64 | `coverage_assignment_at_snap` | string |

</details>

<details><summary>players.csv — 510 rows, 10 columns</summary>

| # | column | dtype |
|---|---|---|
| 1 | `nfl_id` | int64 |
| 2 | `display_name` | string |
| 3 | `draft_year` | int64 |
| 4 | `nfl_position` | string |
| 5 | `birth_date` | date32[day] |
| 6 | `college_name` | string |
| 7 | `college_conference` | string |
| 8 | `draft_round` | int64 |
| 9 | `draft_pick_within_round` | int64 |
| 10 | `draft_overall_pick` | int64 |

</details>

### Expected columns not found under the expected name

| file        | expected                           | status   | actual_match                     |
|:------------|:-----------------------------------|:---------|:---------------------------------|
| player_play | visitor_team_win_probability_added | MISSING  | visitor_team_win_probility_added |


### Sampling interval

**Combine tracking** (PLAYER rows, gaps within `event_id`)

|   n_gaps |   median_s |   n_not_0.1 | share_not_0.1   | share_0.0   | share_>0.1   | share_<0.1_nonzero   |   max_s |
|---------:|-----------:|------------:|:----------------|:------------|:-------------|:---------------------|--------:|
|  424,784 |       0.10 |           0 | 0.00000%        | 0.00000%    | 0.00000%     | 0.00000%             |    0.10 |


Most common gaps (s):

|      |   count |
|-----:|--------:|
| 0.10 |  424784 |


Duplicate (event_id, time) rows: 0


**Game tracking** (gaps within `game_id, play_id, nfl_id`)

| file               |     n_gaps |   median_s |   n_not_0.1 | share_not_0.1   | share_0.0   | share_>0.1   | share_<0.1_nonzero   |   max_s |   dup_rows |
|:-------------------|-----------:|-----------:|------------:|:----------------|:------------|:-------------|:---------------------|--------:|-----------:|
| game_tracking_2023 |  3,614,532 |       0.10 |           3 | 0.00008%        | 0.00000%    | 0.00008%     | 0.00000%             |    0.20 |          0 |
| game_tracking_2024 |  7,719,224 |       0.10 |           3 | 0.00004%        | 0.00000%    | 0.00004%     | 0.00000%             |    0.80 |          0 |
| game_tracking_2025 | 11,005,590 |       0.10 |           2 | 0.00002%        | 0.00000%    | 0.00002%     | 0.00000%             |    0.20 |          0 |


Most common gaps (s):

|      |   game_tracking_2023 |   game_tracking_2024 |   game_tracking_2025 |
|-----:|---------------------:|---------------------:|---------------------:|
| 0.10 |              3614529 |              7719221 |             11005588 |
| 0.20 |                    3 |                    1 |                    2 |
| 0.80 |                    0 |                    2 |                    0 |



## 2. Combine drill coverage

### Every drill (attempts = distinct event_id; position columns = distinct players by combine_position)

|                                                                     |   attempts |   players |   players_DB |   players_DL |   players_OL |   players_TE |   players_WR |
|:--------------------------------------------------------------------|-----------:|----------:|-------------:|-------------:|-------------:|-------------:|-------------:|
| ('FORTY_YARD_DASH', 'FORTY_YARD_DASH')                              |        793 |       418 |          102 |           93 |           95 |           34 |           94 |
| ('SHORT_SHUTTLE', 'SHORT_SHUTTLE')                                  |        223 |       170 |           28 |           38 |           54 |           21 |           29 |
| ('SKILL_DRILLS_DB', 'BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL')       |        124 |       122 |          122 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION') |        241 |       122 |          122 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'BOX_DRILL')                                    |        125 |       122 |          122 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'GAUNTLET_DRILL')                               |        123 |       119 |          119 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'LINE')                                         |         50 |        33 |           33 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'LINE_DRILL')                                   |        167 |        85 |           85 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'TERYL_AUSTIN_DRILL_1')                         |        103 |       101 |          101 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'TERYL_AUSTIN_DRILL_2')                         |        113 |       111 |          111 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DB', 'W_DRILL')                                      |        124 |       121 |          121 |            0 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'BACK_PEDAL_AND_REACT')                         |         58 |        55 |            0 |           55 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'BODY_CONTROL_DRILL')                           |        113 |       111 |            0 |          111 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'FOUR_BAG_AGILITY_DRILL')                       |        112 |       112 |            0 |          112 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION')  |        112 |       112 |            0 |          112 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'PASS_RUSH_DRILL')                              |        217 |       114 |            0 |          114 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'RUN_AND_CLUB_DRILL')                           |        113 |       112 |            0 |          112 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'RUN_THE_HOOP_DRILL')                           |        119 |       109 |            0 |          109 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAKS')                            |        105 |        36 |            0 |           36 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FLAT_WHEEL')                  |         20 |        20 |            0 |           20 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FORWARD')                     |         20 |        20 |            0 |           20 |            0 |            0 |            0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_INSIDE')                      |         18 |        18 |            0 |           18 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'BACK_PEDAL_AND_REACT')                         |          4 |         4 |            0 |            4 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'FOUR_BAG_SHUFFLE_DRILL')                       |          3 |         3 |            0 |            3 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'PASS_RUSH_DRILL')                              |          8 |         4 |            0 |            4 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'SHORT_ZONE_BREAKS')                            |         14 |         4 |            0 |            4 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'SHUFFLE_SPRINT_AND_COD_DRILL')                 |          4 |         4 |            0 |            4 |            0 |            0 |            0 |
| ('SKILL_DRILLS_LB', 'WAVE_DRILL')                                   |          4 |         4 |            0 |            4 |            0 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE')       |        120 |       120 |            0 |            0 |          120 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT')           |         98 |        98 |            0 |            0 |           98 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'OL_PULL_DRILL_FOLD_BLOCK_RIGHT')               |        119 |       119 |            0 |            0 |          119 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'OL_PULL_DRILL_LONG_PULL_RIGHT')                |         93 |        93 |            0 |            0 |           93 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'PASS_PRO-MIRROR_DRILL')                        |         84 |        84 |            0 |            0 |           84 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'PASS_PRO_MIRROR_DRILL')                        |         37 |        37 |            0 |            0 |           37 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'PASS_RUSH_DROP')                               |        239 |       120 |            0 |            0 |          120 |            0 |            0 |
| ('SKILL_DRILLS_OL', 'SCREEN_DRILL')                                 |        120 |       119 |            0 |            0 |          119 |            0 |            0 |
| ('SKILL_DRILLS_TE', 'BLOCK_EXPLOSION')                              |         40 |        39 |            0 |            0 |            0 |           39 |            0 |
| ('SKILL_DRILLS_TE', 'CORNER_ROUTE')                                 |         61 |        30 |            0 |            0 |            0 |           30 |            0 |
| ('SKILL_DRILLS_TE', 'END_ZONE_FADE_RIGHT')                          |         35 |        28 |            0 |            0 |            0 |           28 |            0 |
| ('SKILL_DRILLS_TE', 'FLAT_ROUTE_LEFT')                              |         42 |        42 |            0 |            0 |            0 |           42 |            0 |
| ('SKILL_DRILLS_TE', 'GAUNTLET_DRILL')                               |         81 |        41 |            0 |            0 |            0 |           41 |            0 |
| ('SKILL_DRILLS_TE', 'HOOK_ROUTE_RIGHT')                             |         45 |        41 |            0 |            0 |            0 |           41 |            0 |
| ('SKILL_DRILLS_TE', 'IN_ROUTE_LEFT')                                |         43 |        40 |            0 |            0 |            0 |           40 |            0 |
| ('SKILL_DRILLS_TE', 'OVER_SHOULDER_ADJUST')                         |         34 |        30 |            0 |            0 |            0 |           30 |            0 |
| ('SKILL_DRILLS_TE', 'OVER_THE_SHOULDER_ADJUST')                     |         12 |        12 |            0 |            0 |            0 |           12 |            0 |
| ('SKILL_DRILLS_TE', 'WHEEL_ROUTE_LEFT')                             |         45 |        40 |            0 |            0 |            0 |           40 |            0 |
| ('SKILL_DRILLS_WR', 'CIRCUS_ROUTE_LEFT')                            |         43 |        37 |            0 |            0 |            0 |            0 |           37 |
| ('SKILL_DRILLS_WR', 'COMEBACK_ROUTE_RIGHT')                         |        110 |        98 |            0 |            0 |            0 |            0 |           98 |
| ('SKILL_DRILLS_WR', 'CURL_ROUTE_RIGHT')                             |        110 |       103 |            0 |            0 |            0 |            0 |          103 |
| ('SKILL_DRILLS_WR', 'DAGGER_ROUTE_LEFT')                            |        115 |       107 |            0 |            0 |            0 |            0 |          107 |
| ('SKILL_DRILLS_WR', 'GAUNTLET_DRILL')                               |        200 |       107 |            0 |            0 |            0 |            0 |          107 |
| ('SKILL_DRILLS_WR', 'GO_ROUTE_RIGHT')                               |        105 |        98 |            0 |            0 |            0 |            0 |           98 |
| ('SKILL_DRILLS_WR', 'OVER_SHOULDER_ADJUST')                         |        101 |       100 |            0 |            0 |            0 |            0 |          100 |
| ('SKILL_DRILLS_WR', 'POST_CORNER_ROUTE_LEFT')                       |         80 |        70 |            0 |            0 |            0 |            0 |           70 |
| ('SKILL_DRILLS_WR', 'POST_CORNER_ROUTE_RIGHT')                      |        111 |        96 |            0 |            0 |            0 |            0 |           96 |
| ('SKILL_DRILLS_WR', 'RED_ZONE_FADE_RIGHT')                          |        112 |        98 |            0 |            0 |            0 |            0 |           98 |
| ('SKILL_DRILLS_WR', 'SLANT_ROUTE_LEFT')                             |        110 |       107 |            0 |            0 |            0 |            0 |          107 |
| ('SKILL_DRILLS_WR', 'SLOT_SAIL_ROUTE_RIGHT')                        |        106 |        98 |            0 |            0 |            0 |            0 |           98 |
| ('SKILL_DRILLS_WR', 'SLOT_STRIKE_ROUTE_LEFT')                       |        102 |       101 |            0 |            0 |            0 |            0 |          101 |
| ('SKILL_DRILLS_WR', 'SPEED_OUT_LEFT')                               |         37 |        31 |            0 |            0 |            0 |            0 |           31 |
| ('SKILL_DRILLS_WR', 'SPEED_OUT_ROUTE_LEFT')                         |         87 |        76 |            0 |            0 |            0 |            0 |           76 |
| ('THREE_CONE_DRILL', 'THREE_CONE_DRILL')                            |        203 |       160 |           24 |           45 |           48 |           19 |           24 |


### Hoop / arc drill search

Drill names containing 'HOOP' (case-insensitive): `RUN_THE_HOOP_DRILL`

No DL/LB drill name contains CIRCLE, ARC, LOOP, BEND or similar. To catch arc drills with uninformative names, every DL/LB drill is ranked by how much it turns (median per attempt, frames with s > 1 yd/s):

|                                                                    |   abs_turn_deg |   net_turn_deg |   share_fast_turn |
|:-------------------------------------------------------------------|---------------:|---------------:|------------------:|
| ('SKILL_DRILLS_DL', 'FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION') |          763.7 |         -111.0 |               0.1 |
| ('SKILL_DRILLS_LB', 'FOUR_BAG_SHUFFLE_DRILL')                      |          655.4 |          123.8 |               0.1 |
| ('SKILL_DRILLS_LB', 'WAVE_DRILL')                                  |          649.1 |         -251.1 |               0.1 |
| ('SKILL_DRILLS_DL', 'FOUR_BAG_AGILITY_DRILL')                      |          646.3 |          204.1 |               0.1 |
| ('SKILL_DRILLS_DL', 'RUN_THE_HOOP_DRILL')                          |          484.9 |           25.9 |               0.3 |
| ('SKILL_DRILLS_DL', 'BACK_PEDAL_AND_REACT')                        |          458.4 |         -184.5 |               0.1 |
| ('SKILL_DRILLS_LB', 'BACK_PEDAL_AND_REACT')                        |          439.9 |         -176.1 |               0.0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FLAT_WHEEL')                 |          314.0 |           48.9 |               0.1 |
| ('SKILL_DRILLS_DL', 'RUN_AND_CLUB_DRILL')                          |          290.1 |          178.8 |               0.1 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_INSIDE')                     |          257.8 |         -243.3 |               0.1 |
| ('SKILL_DRILLS_LB', 'SHORT_ZONE_BREAKS')                           |          253.8 |          111.1 |               0.1 |
| ('SKILL_DRILLS_DL', 'BODY_CONTROL_DRILL')                          |          227.5 |           -2.9 |               0.2 |
| ('SKILL_DRILLS_LB', 'SHUFFLE_SPRINT_AND_COD_DRILL')                |          218.6 |         -186.6 |               0.0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAKS')                           |          156.5 |          -73.8 |               0.0 |
| ('SKILL_DRILLS_DL', 'SHORT_ZONE_BREAK_FORWARD')                    |          135.8 |          105.9 |               0.0 |
| ('SKILL_DRILLS_DL', 'PASS_RUSH_DRILL')                             |          113.6 |          -33.5 |               0.0 |
| ('SKILL_DRILLS_LB', 'PASS_RUSH_DRILL')                             |           85.3 |           15.9 |               0.0 |


### RUN_THE_HOOP_DRILL detail

- Attempts: 119; players: 109

- Attempts per player:

|   attempts |   players |
|-----------:|----------:|
|          1 |        99 |
|          2 |        10 |


- Frames per attempt (10 Hz):

|   count |   mean |   std |   min |   25% |   50% |   75% |   max |
|--------:|-------:|------:|------:|------:|------:|------:|------:|
|   119.0 |   76.6 |   5.1 |  64.0 |  73.5 |  76.0 |  79.0 |  96.0 |


- Players by nfl_position x draft year:

| nfl_position   |   2023 |   2024 |   2025 |   All |
|:---------------|-------:|-------:|-------:|------:|
| DE             |     12 |     12 |      9 |    33 |
| DT             |      8 |     15 |     20 |    43 |
| NT             |      2 |      1 |      1 |     4 |
| OLB            |     10 |      7 |     12 |    29 |
| All            |     32 |     35 |     42 |   109 |


- combine_position of hoop runners: {'DL': 109}

- Direction is **not** encoded in the drill name (only one hoop name exists). The path is a figure-8: every attempt contains one clockwise lobe and one counter-clockwise lobe, so each attempt measures both turn directions (verified per attempt in Section 3).

### THREE_CONE_DRILL tracking coverage

- Attempts: 203; players with tracking: 160; attempts per player: {1: 122, 2: 33, 3: 5}

- Frames per attempt: median 79, range 10–101

- Official `three_cone` time in combine_results: 180 players. Tracking AND official: 150; tracking only: 10; official only: 30

| combine_position   |   tracking |   official |   both |
|:-------------------|-----------:|-----------:|-------:|
| DB                 |         24 |         25 |     24 |
| DL                 |         45 |         43 |     42 |
| OL                 |         48 |         61 |     45 |
| TE                 |         19 |         18 |     17 |
| WR                 |         24 |         33 |     22 |


- Edge-relevant (DE/OLB/DT/NT) players with tracking: {'DT': 18, 'DE': 16, 'OLB': 10, 'NT': 1}

### SHORT_SHUTTLE tracking coverage

- Attempts: 223; players with tracking: 170; attempts per player: {1: 128, 2: 33, 3: 7, 4: 2}

- Frames per attempt: median 51, range 11–202

- Official `short_shuttle` time in combine_results: 201 players. Tracking AND official: 160; tracking only: 10; official only: 41

| combine_position   |   tracking |   official |   both |
|:-------------------|-----------:|-----------:|-------:|
| DB                 |         28 |         33 |     28 |
| DL                 |         38 |         46 |     35 |
| OL                 |         54 |         64 |     51 |
| TE                 |         21 |         20 |     20 |
| WR                 |         29 |         38 |     26 |


- Edge-relevant (DE/OLB/DT/NT) players with tracking: {'DT': 16, 'DE': 12, 'OLB': 10}


_Context_: 510 of 510 cohort players have any combine tracking.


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


## 4. Game pass-rush snaps

player_play has 314,197 rows, all for the 497 cohort players (it is not a full-roster file: only cohort players appear). Seasons/types: {(2023, 'POST'): 13, (2023, 'PRE'): 49, (2023, 'REG'): 271, (2024, 'POST'): 13, (2024, 'PRE'): 49, (2024, 'REG'): 272, (2025, 'POST'): 13, (2025, 'PRE'): 49, (2025, 'REG'): 272} games.

### Who lines up on the edge

Cohort players by nfl_position: {'DT': 47, 'DE': 36, 'OLB': 30, 'NT': 5} (no ILB/MLB edge candidates of note).

Row counts, nfl_position × lined_up_position (all plays, before filtering):

| nfl_position   |   BOX_SAFETY |    CB |   EDGE |   HIGH_SAFETY |   INTERIOR_LINE |   MLB |   NA |   OLB |   SLOT_CB |   TE |
|:---------------|-------------:|------:|-------:|--------------:|----------------:|------:|-----:|------:|----------:|-----:|
| DE             |            0 |     3 |  16413 |             0 |            6934 |    64 |  137 |    17 |        36 |    0 |
| OLB            |            0 |    33 |  19389 |             0 |            1115 |    59 |   91 |    56 |       581 |    0 |
| DT             |            0 |     0 |    987 |             0 |           19663 |     2 |  136 |     0 |         1 |    1 |
| NT             |            0 |     0 |     42 |             0 |            2460 |     0 |   15 |     0 |         0 |    0 |
| ILB            |            0 |     4 |     28 |             1 |               6 |   248 |    7 |    77 |        18 |    0 |
| MLB            |            0 |     3 |     35 |             0 |               5 |    93 |    1 |   111 |        34 |    0 |
| SS             |          176 |   726 |    934 |         13559 |              92 |   804 |  142 |  3192 |      5337 |    0 |
| CB             |           37 | 33826 |    321 |           571 |              12 |   316 |  206 |  1830 |      7336 |    0 |
| FS             |           53 |   249 |    247 |         11461 |              14 |   236 |  103 |  1075 |      1192 |    0 |


`EDGE` is an explicit alignment label and is the edge alignment. The `OLB` *alignment* label is used almost entirely for off-ball defenders (safeties/CBs), not for edge rushers.

### Pass-rush snap definitions

Universe: cohort DE/OLB/DT/NT rows on pass plays (pass_result in C, I, S, IN, R), excluding play_nullified_by_penalty == 'Y' (2,179 rows removed).

- (a) pass play & `player_get_off` not null

- (b) pass play & `lined_up_position == 'EDGE'`

- (c) *(added)* pass play & `blitzing == True`. For DL, `blitzing` is True/False on ~94% of pass-play rows and False marks dropping into coverage, so it reads as "rushed the passer".

Rows (player-snaps) by definition:

| nfl_position   |   def_a |   def_b |   def_c |
|:---------------|--------:|--------:|--------:|
| DE             |   11885 |    9107 |   12629 |
| DT             |    9820 |     504 |   10980 |
| NT             |     973 |      18 |    1169 |
| OLB            |   10237 |   11214 |   10779 |
| total          |   32915 |   20843 |   35557 |


Overlap:

| set             |     rows |
|:----------------|---------:|
| (a) only        | 14427.00 |
| (b) only        |  2355.00 |
| (a) ∩ (b)       | 18488.00 |
| (a) ∪ (b)       | 35270.00 |
| Jaccard (a),(b) |     0.52 |
| (a) ∩ (c)       | 32843.00 |
| (c) not (a)     |  2714.00 |
| (a) not (c)     |    72.00 |


Rows where the player dropped into coverage (`blitzing == False`): 1,887; 1% of those still have a `player_get_off`, so (a) includes some non-rush snaps.

**Working definition used below:** (a) minus snaps flagged `blitzing == False` → 32,892 player-snaps. Saved to `cache/pass_rush_snaps.parquet`.

### Pass-rush snaps per player (working definition, all seasons pooled)

| nfl_position   |   count |   mean |    std |   min |    25% |    50% |    75% |     max |
|:---------------|--------:|-------:|-------:|------:|-------:|-------:|-------:|--------:|
| DE             |   35.00 | 339.00 | 303.00 | 19.00 | 114.00 | 253.00 | 448.00 | 1284.00 |
| DT             |   47.00 | 209.00 | 222.00 | 15.00 |  70.00 | 141.00 | 256.00 | 1016.00 |
| NT             |    5.00 | 195.00 | 146.00 | 76.00 |  83.00 | 172.00 | 206.00 |  436.00 |
| OLB            |   28.00 | 365.00 | 399.00 | 26.00 |  69.00 | 184.00 | 536.00 | 1267.00 |


Players at or above each snap threshold:

| nfl_position   |   ≥1 |   ≥50 |   ≥100 |   ≥200 |   ≥400 |
|:---------------|-----:|------:|-------:|-------:|-------:|
| DE             |   35 |    31 |     28 |     23 |      9 |
| DT             |   47 |    39 |     28 |     16 |      5 |
| NT             |    5 |     5 |      3 |      2 |      1 |
| OLB            |   28 |    24 |     20 |     12 |      8 |


![snaps](fig4_snaps_per_player.png)

Players whose pass-rush snaps are ≥ 50% from the EDGE alignment:

| nfl_position   |   mostly_edge |   players |
|:---------------|--------------:|----------:|
| DE             |            28 |        35 |
| DT             |             0 |        47 |
| NT             |             0 |         5 |
| OLB            |            28 |        28 |


### Outcome columns on pass-rush snaps (share non-null)

| nfl_position   |   time_to_pressure |   quick_pressure |   sack |   time_to_qb_hurry |   unblocked_pressure |   player_get_off |
|:---------------|-------------------:|-----------------:|-------:|-------------------:|---------------------:|-----------------:|
| DE             |              0.111 |            0.110 |  0.994 |              0.115 |                0.994 |            1.000 |
| DT             |              0.073 |            0.072 |  0.995 |              0.074 |                0.996 |            1.000 |
| NT             |              0.067 |            0.066 |  0.998 |              0.067 |                0.998 |            1.000 |
| OLB            |              0.125 |            0.123 |  0.996 |              0.127 |                0.996 |            1.000 |
| all            |              0.103 |            0.102 |  0.995 |              0.105 |                0.995 |            1.000 |


Interpretation: `time_to_pressure` is non-null **only when that player generated a pressure** (pressure rate = 10.3% of pass-rush snaps), so null means "no pressure", not missing. `quick_pressure` is only filled on pressure snaps; `time_to_qb_hurry` equals `time_to_pressure` wherever both exist. `sack` is 0/0.5/1 on 100% of snaps. Pressures per player: median 13.

### Do pass-rush snaps have tracking?

Event labels present in game tracking (rows):

| event                     |   game_tracking_2023 |   game_tracking_2024 |   game_tracking_2025 |
|:--------------------------|---------------------:|---------------------:|---------------------:|
| ball_snap                 |                50813 |               108626 |               154839 |
| pass_forward              |                31422 |                64826 |                91231 |
| tackle                    |                29011 |                64072 |                91186 |
| first_contact             |                28345 |                64745 |                91278 |
| pass_arrived              |                23967 |                48877 |                68478 |
| pass_outcome_caught       |                18845 |                39397 |                54929 |
| handoff                   |                14053 |                31977 |                46564 |
| pass_outcome_incomplete   |                10862 |                22030 |                31977 |
| play_action               |                 8274 |                17841 |                25740 |
| out_of_bounds             |                 6082 |                12225 |                16484 |
| autoevent_passinterrupted |                 4237 |                 9302 |                11209 |
| run                       |                 2899 |                 6177 |                 7513 |
| qb_sack                   |                 2104 |                 4386 |                 6039 |
| man_in_motion             |                 1827 |                 3054 |                 5653 |
| line_set                  |                 1610 |                 2942 |                 4207 |
| play_submit               |                 1264 |                 2648 |                 3869 |
| touchdown                 |                 1174 |                 2604 |                 4016 |
| dropped_pass              |                  807 |                 1718 |                 2971 |
| pass_outcome_interception |                  754 |                 1369 |                 2141 |
| pass_outcome_touchdown    |                  646 |                 1451 |                 2178 |
| pass_tipped               |                  561 |                 1106 |                 1984 |
| fumble                    |                  496 |                 1309 |                 1540 |
| qb_kneel                  |                  493 |                 1018 |                 1591 |
| qb_slide                  |                  419 |                  783 |                 1158 |
| shift                     |                  397 |                    0 |                   26 |
| fumble_offense_recovered  |                  316 |                  787 |                  956 |
| fumble_defense_recovered  |                  304 |                  727 |                 1001 |
| qb_sneak                  |                  293 |                  743 |                 1073 |
| qb_strip_sack             |                  249 |                  480 |                  682 |
| lateral                   |                  151 |                  494 |                  701 |
| pass_shovel               |                  134 |                  289 |                  334 |
| snap_direct               |                  108 |                  122 |                  450 |
| autoevent_playaction      |                   96 |                 2348 |                    0 |
| two_point_conversion      |                   91 |                  103 |                  210 |
| qb_spike                  |                   77 |                  180 |                  307 |
| penalty_flag              |                   52 |                   92 |                  225 |
| run_attempt               |                   41 |                  659 |                  580 |
| touchback                 |                   39 |                  110 |                  232 |
| huddle_break_offense      |                   25 |                   22 |                   34 |
| huddle_start_offense      |                   15 |                   13 |                   11 |
| safety                    |                   10 |                   21 |                   43 |
| penalty_declined          |                    6 |                    2 |                    5 |
| penalty_accepted          |                    6 |                   13 |                   20 |
| field_goal_attempt        |                    2 |                    0 |                    0 |
| kick_recovered            |                    0 |                    4 |                    0 |
| two_point_play            |                    0 |                    1 |                    0 |
| punt_land                 |                    0 |                    1 |                    0 |
| punt_fake                 |                    0 |                    1 |                    0 |


Share of pass-rush snaps with frames for that (game_id, play_id, nfl_id), and with a `ball_snap` event on the play:

| season_type   |   has_tracking |   has_ball_snap |
|:--------------|---------------:|----------------:|
| POST          |          1.000 |           1.000 |
| PRE           |          1.000 |           1.000 |
| REG           |          1.000 |           1.000 |
| all           |          1.000 |           1.000 |


Missing tracking: 0 snaps across 0 games (by season_type {}).

Reverse check: 99.2% of tracked (game, play, player) tuples appear in player_play.

### Preseason / unmatched games

Tracked games: 1001; tracked game_ids not in games.csv: **0**.

games.csv already contains preseason (`season_type == 'PRE'`). Tracked games by type:

|                |   games | first                   | last                    |
|:---------------|--------:|:------------------------|:------------------------|
| (2023, 'POST') |      13 | 2024-01-13T21:33:31.600 | 2024-02-11T23:43:04.400 |
| (2023, 'PRE')  |      49 | 2023-08-04T00:12:43.100 | 2023-08-28T00:11:50.400 |
| (2023, 'REG')  |     271 | 2023-09-08T00:23:37.300 | 2024-01-08T01:29:18.600 |
| (2024, 'POST') |      13 | 2025-01-11T21:34:36.600 | 2025-02-09T23:42:11.000 |
| (2024, 'PRE')  |      49 | 2024-08-02T00:11:49.800 | 2024-08-26T00:08:34.900 |
| (2024, 'REG')  |     272 | 2024-09-06T00:47:17.200 | 2025-01-06T01:31:20.600 |
| (2025, 'POST') |      13 | 2026-01-10T21:34:44.300 | 2026-02-08T23:41:05.900 |
| (2025, 'PRE')  |      49 | 2025-08-01T00:13:30.200 | 2025-08-24T02:06:36.500 |
| (2025, 'REG')  |     272 | 2025-09-05T00:27:08.800 | 2026-01-05T01:24:00.800 |


Pass-rush snaps by season_type: {'REG': 25264, 'PRE': 6250, 'POST': 1378}. Preseason snaps are kept in the counts above; drop them if starters' preseason usage is a concern.


## 5. Opponent visibility

Game tracking contains **only cohort players** (median ~4 tracked players per play; no ball, no QB, no non-cohort linemen). A rusher's blocker is therefore visible only when that blocker is also in the cohort.

Cohort tackles on offence at `T`: 64 players, 42,851 player-snaps (all plays).

|                                                               |   player-snaps |   distinct rushers |
|:--------------------------------------------------------------|---------------:|-------------------:|
| edge-rusher snaps (DE/OLB)                                    |          22099 |                 63 |
| …with a cohort OT on the other side                           |           7887 |                 62 |
| …OT aligned directly across at snap (|Δy| ≤ 2.5, |Δx| ≤ 3 yd) |           2449 |                 59 |


Per-rusher counts of tackle-visible pass-rush snaps:

|                                      |   ≥1 snaps |   ≥10 snaps |   ≥25 snaps |   ≥50 snaps |
|:-------------------------------------|-----------:|------------:|------------:|------------:|
| rushers w/ any cohort OT on field    |         62 |          57 |          52 |          46 |
| rushers w/ cohort OT directly across |         59 |          46 |          32 |          20 |


Lateral gap |Δy| at the snap between rusher and the cohort tackle (yd):

|   count |   10% |   25% |   50% |   75% |   90% |
|--------:|------:|------:|------:|------:|------:|
| 8696.00 |  1.29 |  2.37 |  3.97 |  8.66 |  9.45 |


(The |Δy| count exceeds the snap count because 809 snaps have both cohort tackles on the field.)

A tackle-relative subsample is feasible: 36% of DE/OLB pass-rush snaps have a cohort tackle on the field, and 11% have one aligned directly across. 32 rushers have ≥ 25 directly-across snaps. It is a selected sample (opponents are young tackles only), so use it as a robustness check rather than the main analysis.


## 6. Key table: who has combine tracking AND enough game pass-rush snaps

Positions are `players.nfl_position`. Snaps use the Section 4 working definition (pass play, not nullified, `player_get_off` present, not flagged as dropping into coverage), 2023–25 pooled including preseason unless noted. "EDGE-aligned" counts only snaps with `lined_up_position == 'EDGE'`.

**DE/OLB**

|                            |   2023 |   2024 |   2025 |   pooled |
|:---------------------------|-------:|-------:|-------:|---------:|
| players                    |     26 |     19 |     21 |       66 |
| any hoop                   |     22 |     19 |     21 |       62 |
| 2+ hoop                    |      0 |      4 |      2 |        6 |
| 50+ snaps                  |     23 |     17 |     15 |       55 |
| 100+ snaps                 |     23 |     15 |     10 |       48 |
| 200+ snaps                 |     18 |     12 |      5 |       35 |
| **hoop & 100+**            |     20 |     15 |     10 |       45 |
| hoop & 50+                 |     20 |     17 |     15 |       52 |
| hoop & 200+                |     16 |     12 |      5 |       33 |
| hoop & 100+ (no preseason) |     15 |     13 |      8 |       36 |
| hoop & 100+ EDGE-aligned   |     17 |     14 |      8 |       39 |
| 2+ hoop & 100+             |      0 |      3 |      2 |        5 |
| any 3-cone trk             |     12 |      6 |      8 |       26 |
| 3-cone & 100+              |     11 |      5 |      4 |       20 |
| hoop & 3-cone & 100+       |     11 |      5 |      4 |       20 |

**DE/OLB/DT**

|                            |   2023 |   2024 |   2025 |   pooled |
|:---------------------------|-------:|-------:|-------:|---------:|
| players                    |     34 |     36 |     43 |      113 |
| any hoop                   |     30 |     34 |     41 |      105 |
| 2+ hoop                    |      0 |      5 |      5 |       10 |
| 50+ snaps                  |     30 |     32 |     32 |       94 |
| 100+ snaps                 |     29 |     25 |     22 |       76 |
| 200+ snaps                 |     22 |     19 |     10 |       51 |
| **hoop & 100+**            |     26 |     24 |     20 |       70 |
| hoop & 50+                 |     27 |     30 |     30 |       87 |
| hoop & 200+                |     20 |     19 |     10 |       49 |
| hoop & 100+ (no preseason) |     19 |     21 |     17 |       57 |
| hoop & 100+ EDGE-aligned   |     17 |     14 |      8 |       39 |
| 2+ hoop & 100+             |      0 |      4 |      3 |        7 |
| any 3-cone trk             |     18 |     12 |     14 |       44 |
| 3-cone & 100+              |     15 |      9 |      8 |       32 |
| hoop & 3-cone & 100+       |     15 |      8 |      8 |       31 |

**DE/OLB/DT/NT**

|                            |   2023 |   2024 |   2025 |   pooled |
|:---------------------------|-------:|-------:|-------:|---------:|
| players                    |     37 |     37 |     44 |      118 |
| any hoop                   |     32 |     35 |     42 |      109 |
| 2+ hoop                    |      0 |      5 |      5 |       10 |
| 50+ snaps                  |     33 |     33 |     33 |       99 |
| 100+ snaps                 |     31 |     26 |     22 |       79 |
| 200+ snaps                 |     23 |     20 |     10 |       53 |
| **hoop & 100+**            |     27 |     25 |     20 |       72 |
| hoop & 50+                 |     29 |     31 |     31 |       91 |
| hoop & 200+                |     20 |     20 |     10 |       50 |
| hoop & 100+ (no preseason) |     19 |     22 |     17 |       58 |
| hoop & 100+ EDGE-aligned   |     17 |     14 |      8 |       39 |
| 2+ hoop & 100+             |      0 |      4 |      3 |        7 |
| any 3-cone trk             |     19 |     12 |     14 |       45 |
| 3-cone & 100+              |     16 |      9 |      8 |       33 |
| hoop & 3-cone & 100+       |     15 |      8 |      8 |       31 |

### Where DE/OLB players drop out

|                             |   players |
|:----------------------------|----------:|
| DE/OLB in cohort            |        66 |
| no hoop tracking            |         4 |
| of which < 100 snaps anyway |         1 |
| hoop but < 100 snaps        |        17 |
| hoop & 100+                 |        45 |


### The 45 DE/OLB in the main intersection (hoop & 100+ snaps)

| display_name           | nfl_position   |   draft_year |   hoop |   snaps |   snaps_reg |   snaps_edge |
|:-----------------------|:---------------|-------------:|-------:|--------:|------------:|-------------:|
| Byron Young            | OLB            |         2023 |      1 |    1267 |        1259 |         1249 |
| Tuli Tuipulotu         | OLB            |         2023 |      1 |    1202 |        1170 |         1053 |
| YaYa Diaby             | OLB            |         2023 |      1 |    1184 |        1150 |         1105 |
| Jared Verse            | OLB            |         2024 |      2 |    1061 |        1061 |         1027 |
| Keion White            | DE             |         2023 |      1 |     989 |         920 |          579 |
| Will McDonald          | OLB            |         2023 |      1 |     890 |         830 |          861 |
| Dante Stills           | DE             |         2023 |      1 |     812 |         745 |           96 |
| Braden Fiske           | DE             |         2024 |      1 |     807 |         807 |          147 |
| Laiatu Latu            | DE             |         2024 |      1 |     766 |         745 |          745 |
| Tavius Robinson        | OLB            |         2023 |      1 |     703 |         601 |          588 |
| Lukas Van Ness         | DE             |         2023 |      1 |     669 |         609 |          595 |
| Isaiah McGuire         | DE             |         2023 |      1 |     605 |         486 |          588 |
| Chop Robinson          | OLB            |         2024 |      1 |     566 |         531 |          554 |
| Austin Booker          | DE             |         2024 |      2 |     556 |         478 |          542 |
| Jalyx Hunt             | OLB            |         2024 |      1 |     526 |         503 |          499 |
| Jalen Redmond          | DE             |         2023 |      1 |     506 |         436 |           90 |
| Dylan Horton           | DE             |         2023 |      1 |     389 |         335 |          385 |
| Tyler Lacy             | DE             |         2023 |      1 |     388 |         302 |           70 |
| Jaylen Harrell         | OLB            |         2024 |      1 |     342 |         288 |          337 |
| Nic Scourton           | OLB            |         2025 |      1 |     327 |         320 |          317 |
| Donovan Ezeiruaku      | DE             |         2025 |      1 |     318 |         290 |          315 |
| Elijah Roberts         | DE             |         2025 |      1 |     312 |         278 |           22 |
| Isaiah Foskey          | DE             |         2023 |      1 |     289 |          89 |          281 |
| Justin Eboigbe         | DE             |         2024 |      1 |     284 |         210 |           45 |
| Ashton Gillotte        | DE             |         2025 |      2 |     282 |         243 |          223 |
| Brenton Cox            | DE             |         2023 |      1 |     265 |         149 |          259 |
| Javon Solomon          | DE             |         2024 |      1 |     248 |         178 |          201 |
| Caleb Murphy           | OLB            |         2023 |      1 |     242 |         100 |          219 |
| Jordan Burch           | OLB            |         2025 |      1 |     233 |         209 |          225 |
| Eric Watts             | DE             |         2024 |      1 |     232 |         140 |          222 |
| Cedric Johnson         | DE             |         2024 |      2 |     231 |         180 |          207 |
| Robert Beal            | DE             |         2023 |      1 |     219 |         128 |          217 |
| Marshawn Kneeland      | DE             |         2024 |      1 |     214 |         190 |          184 |
| Jack Sawyer            | OLB            |         2025 |      1 |     190 |         134 |          185 |
| Javontae Jean-Baptiste | OLB            |         2024 |      1 |     187 |         133 |          167 |
| Isaiah Land            | DE             |         2023 |      1 |     181 |          68 |          180 |
| Nick Hampton           | OLB            |         2023 |      1 |     178 |          80 |          178 |
| Princely Umanmielen    | OLB            |         2025 |      1 |     175 |         131 |          174 |
| Thomas Incoom          | OLB            |         2023 |      1 |     171 |          37 |          166 |
| Barryn Sorrell         | DE             |         2025 |      1 |     134 |         113 |          107 |
| Jose Ramirez           | OLB            |         2023 |      1 |     118 |          23 |          114 |
| Myles Cole             | DE             |         2024 |      1 |     117 |          53 |          108 |
| Solomon Byrd           | DE             |         2024 |      1 |     110 |           9 |          110 |
| Tyrion Ingram-Dawkins  | DE             |         2025 |      2 |     107 |          61 |           53 |
| Oluwafemi Oladejo      | OLB            |         2025 |      1 |     104 |          78 |          102 |



## 7. Example pass-rush trajectories

Normalisation: LOS x from `player_play` (`yardline_side`, `yardline_number`, `possession_team`, `play_direction`), since game tracking has no ball. Plays moving left are rotated 180° so the offence always moves toward +x; LOS at x = 0. Frames run from `ball_snap` to the first pass/sack/run event (cap 5 s).

LOS sanity check — rusher x relative to the computed LOS at the snap. With the offence moving toward +x the defence lines up at small positive x, so values should sit just above 0:

| lined_up_position   |    count |    5% |   50% |   95% |
|:--------------------|---------:|------:|------:|------:|
| EDGE                | 18464.00 | -0.07 |  0.53 |  1.09 |
| INTERIOR_LINE       | 14379.00 |  0.04 |  0.62 |  1.15 |
| SLOT_CB             |    45.00 |  0.12 |  0.62 |  1.16 |


Share of pass-rush snaps with the rusher on the defence's side of the computed LOS at the snap: 94.1%; more than 0.5 yd on the offence's side (a real LOS error): 0.20%.

![trajectories](fig7_rush_trajectories.png)

Player: **Byron Young** (OLB, 1267 pass-rush snaps, 99% at EDGE), the highest-snap mostly-EDGE rusher who also has hoop tracking.


## 8. Extra check: is game bend a measurable player trait?

Not a model — a descriptive check that the game-side metric exists and is stable. Per snap: 90th percentile of s·|dψ/dt| (hoop method (b)) from `ball_snap` to the pass/sack (≤ 4 s), frames with s > 2 yd/s.

- Usable snaps: 31,427 of 32,892 pass-rush snaps.

- DE/OLB snap-level p90: median 2.46 yd/s² (IQR 1.67–3.48); hoop attempt p90 median 5.97 (IQR 5.78–6.23).

- Split-half (odd vs even snaps), 48 DE/OLB with ≥ 100 usable snaps: r = 0.92, Spearman-Brown reliability of the full-sample player mean ≈ 0.96.

- Snap-to-snap SD 1.35 vs between-player SD of means 0.37 yd/s².

- Pressure rate by snap-level quintile of the metric (DE/OLB; descriptive, confounded by play length):

| p90_alat   |    snaps |   pressure_rate |   median_alat |
|:-----------|---------:|----------------:|--------------:|
| Q1         | 4318.000 |           0.036 |         1.121 |
| Q2         | 4317.000 |           0.068 |         1.817 |
| Q3         | 4317.000 |           0.095 |         2.456 |
| Q4         | 4317.000 |           0.131 |         3.240 |
| Q5         | 4317.000 |           0.270 |         4.584 |


![game alat](fig8_game_alat.png)


## Summary (plain language)

**Is the hoop → game bend sample big enough? Yes, by count.** 45 DE/OLB have hoop tracking *and* 100+ pass-rush
snaps, against a target of 25. It stays above 25 under stricter cuts: 36 without preseason, 39 counting only snaps
aligned at EDGE, 33 at 200+ snaps. Adding DTs raises it to 70. Single draft classes are too small (the 2025 class
has only 10), so pool the three years. Using 3-cone tracking instead of the hoop gives only 20 DE/OLB, below target.

**But 45 players only detects fairly strong relationships.** At n = 45, a correlation needs to be about 0.41 to be
detected 80% of the time. Measurement noise shrinks the correlation you observe: with hoop reliability around 0.6
and game reliability around 0.96, an observed 0.41 corresponds to a true correlation of about 0.54. Plan the analysis
around that.

**Weakest link: the hoop measurement itself.**
- 99 of 109 hoop runners ran it once. Only 10 players have a retest, and only 5 of them are in the key intersection.
  The retest correlation for the recommended metric is r = 0.74, but its 95% interval runs from 0.20 to 0.93. The
  clockwise and counter-clockwise halves of the same attempt agree at only r = 0.27.
- Players barely differ on it. The attempt-level 90th-percentile lateral acceleration has a between-player SD of only
  0.37 yd/s² (about 6% of the mean), while the gap between one player's two attempts averages 0.25 yd/s².
- There is a combine-year shift. The recommended hoop metric is 0.29 yd/s² lower in 2025 (about one between-player
  SD), and 2025 positions are stored at a different precision. Standardise hoop metrics within draft year.
- The hoop is a tight, slow turn (radius ≈ 1.3 yd at 2–4 yd/s). Game rushes bend at higher speed over wider arcs. The
  same metric averages 6.0 yd/s² in the hoop vs 2.5 yd/s² over a whole game rush, so the two are not on one scale.

Runner-up: game tracking contains **only cohort players**. There is no ball, no QB and no blockers unless the blocker
is also a 2023–25 draftee. The line of scrimmage has to come from `player_play` (it checks out). A tackle-relative
analysis is possible on the 36% of DE/OLB snaps where a cohort tackle is on the field.

**Surprises**
1. **The hoop drill is a figure-8, not a circle.** One clockwise lobe and one counter-clockwise lobe, then a sprint
   out, so every attempt tests both directions. The hoop size is effectively fixed (fitted radius ≈ 1.3 yd, CV ≈ 12%,
   same course position in all three years).
2. **s²/R is the wrong way to compute lateral acceleration, even with R known.** Players do not run a constant radius.
   They are fastest on the straighter entry and exit, so s²/R roughly doubles the true value. s·dψ/dt agrees with a
   positions-only estimate (r = 0.91, ratio 1.00) and with the NGS `a` column at the apex. Use s·dψ/dt; it also works
   in games, where R is unknown.
3. **Game bend looks like a stable player trait.** A player's odd and even snaps agree at r = 0.92 (48 DE/OLB), and
   the snap-level metric tracks pressure: 4% pressure in the bottom fifth vs 27% in the top fifth. This is promising
   but confounded: longer plays and chasing the QB add turning, and alignment or role may drive the player-level
   stability.
4. **Some columns are coded in ways you need to know.**
   - `time_to_pressure` is null exactly when there was no pressure; null means "no pressure", not missing.
   - `time_to_qb_hurry` duplicates `time_to_pressure`.
   - For DL, `blitzing` means "rushed the passer".
   - The `OLB` alignment label is almost never an edge rusher; `EDGE` is.
5. **Preseason is about 19% of pass-rush snaps.** It is included in `games.csv`, so no tracked game is missing from
   `games.csv`.
6. **Small data-quality points:**
   - The `visitor_team_win_probility_added` typo is real.
   - 11k play descriptions contain line breaks, so `wc -l` overstates `player_play` rows.
   - 2023–24 combine positions are rounded to 1/30 yd (0.1 ft); 2025 positions are not.
   - The tracking is clean 10 Hz: only 8 irregular gaps in 22M rows.

**Before modelling:**
- Measure game bend over the turn itself, not the whole rush. For example, take the frames where the rusher's heading
  swings toward the QB side after crossing the tackle's depth, or the top-k turning frames.
- Report hoop metrics per lobe.
- Use the 10 retest players only as a reliability estimate.
- Correct the hoop → game correlation for attenuation.
- Treat the cohort-tackle subsample as a robustness check.
