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
