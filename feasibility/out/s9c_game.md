### 9.3 Game metric measurability

Rush snaps = DE/OLB, pass play, `lined_up_position == 'EDGE'`, not nullified. Regular season unless noted. Each snap's window runs from `ball_snap` to the earliest of `time_to_pressure`, `pass_forward`/`pass_shovel`, a `qb_sack`/`qb_strip_sack`/`tackle` event, or 2.5 s. Plays are normalised so the offence moves toward +x with the LOS at x = 0. Heading φ is measured from straight upfield (0°) toward the inside (+90°). **Inside** = toward the middle of the field: no ball is tracked, but on the 4,505 EDGE snaps where a cohort center gives the ball's y, this rule picks the ball's side 99.3% of the time.

Rush snaps by season type:

| season_type   |   rush_snaps |   players |
|:--------------|-------------:|----------:|
| POST          |         1016 |        22 |
| PRE           |         3459 |        61 |
| REG           |        15846 |        56 |


Window cutoff reason (REG):

| cutoff          | share   |
|:----------------|:--------|
| cap_2.5s        | 61.1%   |
| pass            | 35.0%   |
| pressure        | 3.5%    |
| end_of_tracking | 0.3%    |
| sack_tackle     | 0.1%    |


Median window 2.5 s.

**Turn window.** A turn is the first run, past the LOS and before the cutoff, of at least 0.3 s where the heading rotates inside at ≥ 45°/s with s ≥ 3 yd/s, starting from a heading within 60° of straight upfield. Apex = the frame of highest curvature in that run.

|                                                                |   snaps |
|:---------------------------------------------------------------|--------:|
| REG rush snaps                                                 |   15846 |
| with ball_snap frame                                           |   15843 |
| rusher crosses LOS before cutoff                               |   14852 |
| any inside-turn run (≥ 45°/s, s ≥ 3, ≥ 0.3 s) before cutoff    |    2187 |
| …that starts from a mostly-upfield heading (turn window found) |    2054 |
| …with ≥ 0.5 s of frames after the apex (flatten computable)    |     868 |


Metric coverage (share of REG rush snaps) and split-half reliability (odd vs even computable snaps, DE/OLB with 100+ REG rush snaps):

| metric                                   | computable_share   |   players_100plus |   median_snaps_used |   split_half_r |   spearman_brown |   snap_mean |   snap_sd |   between_player_sd |
|:-----------------------------------------|:-------------------|------------------:|--------------------:|---------------:|-----------------:|------------:|----------:|--------------------:|
| get-off: player_get_off                  | 88%                |                33 |                 286 |           0.95 |             0.97 |        0.90 |      0.25 |                0.06 |
| get-off: distance at 0.5 s               | 100%               |                33 |                 333 |           0.95 |             0.97 |        0.60 |      0.29 |                0.08 |
| get-off: speed at 0.5 s                  | 100%               |                33 |                 333 |           0.94 |             0.97 |        2.00 |      0.80 |                0.22 |
| bend: p90 lateral accel in turn          | 13%                |                33 |                  34 |           0.64 |             0.78 |        4.37 |      0.97 |                0.34 |
| speed retention: drop turn start→apex    | 13%                |                33 |                  34 |           0.18 |             0.30 |        0.28 |      0.43 |                0.10 |
| speed retention: drop per 100°           | 10%                |                33 |                  23 |          -0.16 |            -0.39 |        1.79 |      2.22 |                0.51 |
| phase: snap → turn start                 | 13%                |                33 |                  34 |           0.32 |             0.49 |        1.62 |      0.45 |                0.13 |
| phase: turn start → apex                 | 13%                |                33 |                  34 |           0.31 |             0.47 |        0.27 |      0.18 |                0.06 |
| flatten: heading change 0.5 s after apex | 5%                 |                32 |                  12 |           0.04 |             0.08 |       25.76 |      8.64 |                2.86 |
| flatten: o − dir gap after apex          | 5%                 |                32 |                  12 |           0.73 |             0.84 |       -0.67 |     38.17 |               22.31 |
| flatten: o − dir gap, baseline-corrected | 5%                 |                32 |                  12 |           0.77 |             0.87 |       -1.92 |     37.87 |               21.93 |


Players available:

|                                              |   players |
|:---------------------------------------------|----------:|
| DE/OLB with 100+ REG EDGE rush snaps         |        33 |
| …of whom have hoop tracking                  |        31 |
| …with 100+ REG snaps that have a turn window |         8 |
| …and have hoop tracking                      |         7 |


**Turn-window sensitivity.** Typical rushes rotate slowly: the median heading rate never exceeds about 15°/s in the first 3 s, so a 45°/s threshold only catches sharp corners. Share of REG rush snaps with any ≥ 0.3 s inside-turn run past the LOS, by cap, turn-rate threshold and speed floor (the 4 s cap is shown only for comparison; the convention is 2.5 s):

| window           | floor 2 yd/s   | floor 3 yd/s   |
|:-----------------|:---------------|:---------------|
| 2.5 s cap, 20°/s | 60%            | 47%            |
| 2.5 s cap, 30°/s | 45%            | 32%            |
| 2.5 s cap, 45°/s | 25%            | 15%            |
| 4.0 s cap, 20°/s | 70%            | 56%            |
| 4.0 s cap, 30°/s | 57%            | 42%            |
| 4.0 s cap, 45°/s | 39%            | 24%            |


Turn-dependent metrics with a loose 20°/s threshold (same floor, cap and everything else):

| metric                                   | computable_share   |   players_100plus |   median_snaps_used |   split_half_r |   spearman_brown |   snap_mean |   snap_sd |   between_player_sd |
|:-----------------------------------------|:-------------------|------------------:|--------------------:|---------------:|-----------------:|------------:|----------:|--------------------:|
| bend: p90 lateral accel in turn          | 43%                |                33 |                 131 |           0.64 |             0.78 |        3.06 |      1.13 |                0.26 |
| speed retention: drop turn start→apex    | 43%                |                33 |                 131 |           0.30 |             0.46 |        0.27 |      0.65 |                0.11 |
| speed retention: drop per 100°           | 24%                |                33 |                  69 |           0.58 |             0.74 |        1.98 |      3.93 |                0.85 |
| phase: snap → turn start                 | 43%                |                33 |                 131 |           0.72 |             0.84 |        1.33 |      0.47 |                0.11 |
| phase: turn start → apex                 | 43%                |                33 |                 131 |           0.41 |             0.58 |        0.39 |      0.31 |                0.05 |
| flatten: heading change 0.5 s after apex | 22%                |                33 |                  66 |          -0.16 |            -0.39 |       18.31 |     11.87 |                1.90 |
| flatten: o − dir gap after apex          | 22%                |                33 |                  66 |           0.72 |             0.83 |        4.44 |     39.00 |                9.46 |
| flatten: o − dir gap, baseline-corrected | 22%                |                33 |                  66 |           0.73 |             0.85 |        3.42 |     38.76 |                9.23 |


Players with enough turn snaps:

|                              |   strict (45°/s) |   loose (20°/s) |
|:-----------------------------|-----------------:|----------------:|
| players with 100+ turn snaps |                8 |              19 |
| …with hoop tracking          |                7 |              18 |
| players with 50+ turn snaps  |               13 |              26 |
| …with hoop tracking          |               12 |              25 |


**Caution on o − dir.** Even in fast running (s > 4 yd/s) each player has a fixed o − dir offset: player medians range -9° to 20° (SD 6.1°), and that offset is itself perfectly repeatable (split-half r = 1.00, 63 players). It may come from how the sensor sits on the pads or from running style; the data cannot tell which. The "baseline-corrected" rows subtract each player's fast-running offset (signed toward the inside). Reliability barely changes (0.83 raw vs 0.85 corrected, loose window), so the after-apex gap holds player-level signal beyond the offset. Two caveats: the snap-level SD is large (about 38°), and the outline's meaning of `o` (shoulder turn) is not verified anywhere in the data.
