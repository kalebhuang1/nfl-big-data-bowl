# Raw schemas (pyarrow-inferred, NA treated as null)


## combine_results.csv — 510 rows, 18 columns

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

## combine_tracking.csv — 463,189 rows, 14 columns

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

## game_tracking_2023.csv — 3,665,443 rows, 12 columns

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

## game_tracking_2024.csv — 7,827,944 rows, 12 columns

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

## game_tracking_2025.csv — 11,160,903 rows, 12 columns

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

## games.csv — 1,002 rows, 7 columns

| # | column | dtype |
|---|---|---|
| 1 | `game_id` | int64 |
| 2 | `game_key` | int64 |
| 3 | `season` | int64 |
| 4 | `season_type` | string |
| 5 | `week` | int64 |
| 6 | `home_team_abbr` | string |
| 7 | `visitor_team_abbr` | string |

## player_career_successes.csv — 510 rows, 9 columns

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

## player_play.csv — 314,197 rows, 64 columns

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

## players.csv — 510 rows, 10 columns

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
