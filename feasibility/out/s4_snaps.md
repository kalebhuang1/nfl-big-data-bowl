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
