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
