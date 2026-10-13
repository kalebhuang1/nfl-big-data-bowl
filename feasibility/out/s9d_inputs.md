### 9.4 Coverage of the remaining outline inputs

These are counts only. "Link B pool" = DE/OLB with hoop tracking and 100+ regular-season EDGE rush snaps; "turn snaps" use the loose (20°/s) window from 9.3.

|                                       |   all DE/OLB |   hoop & 100+ REG EDGE snaps (Link B pool) |   hoop & 50+ turn snaps (loose window) |
|:--------------------------------------|-------------:|-------------------------------------------:|---------------------------------------:|
| players                               |           66 |                                         31 |                                     25 |
| official three_cone                   |           24 |                                          8 |                                      7 |
| official short_shuttle                |           25 |                                          9 |                                      7 |
| official three_cone AND short_shuttle |           21 |                                          6 |                                      5 |
| ten_yd_split                          |           53 |                                         21 |                                     16 |
| combine_weight                        |           66 |                                         31 |                                     25 |
| arm_length                            |           66 |                                         31 |                                     25 |
| wing_span                             |           66 |                                         31 |                                     25 |
| hand_size                             |           66 |                                         31 |                                     25 |
| 3-cone tracking                       |           26 |                                         11 |                                      9 |
| shuttle tracking                      |           22 |                                          7 |                                      5 |


- `games.csv` columns: game_id, game_key, season, season_type, week, home_team_abbr, visitor_team_abbr. There is no stadium, roof or surface field, so ground friction cannot be estimated from the competition data.

- Combine tracking columns: draft_year, event_id, nfl_id, entity_type, time, drill_type, drill_name, attempt, x, y, s, a, dis, dir. There is no orientation (`o`), as the outline expects.
