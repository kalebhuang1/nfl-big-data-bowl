# STRAIN vs. expected pressure vs. Edge Speed Score

STRAIN variants differ in the distance floor and in smoothing (average of the current and previous frames, never future ones). xP and ghost QB are season-held-out (04).

## 1. Frame level: flagging a pressure in the next 1 s (AUC)

343,281 frames (the same frames xP is scored on).

| signal                                |   fixed spot |   ghost QB |
|:--------------------------------------|-------------:|-----------:|
| distance to QB spot (closer = higher) |        0.762 |      0.766 |
| STRAIN, raw, 1-yd floor               |        0.629 |      0.644 |
| STRAIN, raw, 2-yd floor               |        0.622 |      0.641 |
| STRAIN, smoothed 0.3 s, 1-yd floor    |        0.655 |      0.662 |
| STRAIN, smoothed 0.5 s, 1-yd floor    |        0.677 |      0.678 |
| STRAIN, smoothed 0.5 s, 2-yd floor    |        0.670 |      0.675 |
| xP (trained model)                    |        0.835 |      0.841 |
| xP + STRAIN features (trained model)  |      nan     |      0.843 |


Player-level STRAIN below uses: **smoothed 0.5 s, 1-yd floor**.

## 2a. Player level: first half → second half of each player's rushes

30 DE/OLB with 100+ rushes; rushes in game order, split in half. For reference, the STRAIN paper (QB tracked) reports r = 0.63 with pressure rate, 0.85 early-vs-later stability, and 0.32 for early STRAIN → later pressure rate (vs 0.10 for pressure rate itself).

|                                       |   repeatability (odd vs even rushes) |   same metric, early vs later |   early metric → LATER pressure rate |   r with pressure rate (same rushes) |
|:--------------------------------------|-------------------------------------:|------------------------------:|-------------------------------------:|-------------------------------------:|
| pressure rate (actual)                |                                 0.77 |                          0.34 |                                 0.34 |                               nan    |
| STRAIN, fixed spot                    |                                 0.85 |                          0.73 |                                 0.33 |                                 0.45 |
| STRAIN, ghost QB                      |                                 0.87 |                          0.75 |                                 0.43 |                                 0.56 |
| peak xP, fixed spot                   |                                 0.97 |                          0.76 |                                 0.25 |                                 0.56 |
| peak xP, ghost QB                     |                                 0.95 |                          0.76 |                                 0.28 |                                 0.60 |
| peak xP + STRAIN features             |                                 0.94 |                          0.73 |                                 0.30 |                                 0.62 |
| Rush Threat Score (STRAIN + xP blend) |                                 0.94 |                          0.79 |                                 0.40 |                                 0.62 |
| Edge Speed Score                      |                                 0.91 |                          0.83 |                                 0.37 |                                 0.61 |


## 2b. Player level: one season → the next season

28 season-to-season pairs from 18 DE/OLB with 50+ rushes in both seasons (a player can appear twice, so the pairs are not fully independent).

|                                       |   same metric, early vs later |   early metric → LATER pressure rate |
|:--------------------------------------|------------------------------:|-------------------------------------:|
| pressure rate (actual)                |                          0.39 |                                 0.39 |
| STRAIN, fixed spot                    |                          0.59 |                                 0.64 |
| STRAIN, ghost QB                      |                          0.57 |                                 0.59 |
| peak xP, fixed spot                   |                          0.72 |                                 0.75 |
| peak xP, ghost QB                     |                          0.70 |                                 0.73 |
| peak xP + STRAIN features             |                          0.70 |                                 0.72 |
| Rush Threat Score (STRAIN + xP blend) |                          0.73 |                                 0.73 |
| Edge Speed Score                      |                          0.70 |                                 0.48 |

