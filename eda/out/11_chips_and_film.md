# Chips, scrambles and the film shortlist

TE chip = a tracked TE lined up within 4 yd of the edge rusher who comes within 1.0 yd of him in the first 2.0 s. Detectable on 912 rushes (7%); chips found on 338. RBs are not tracked, so RB chips are invisible.

## Chipped vs not (rushes with a tracked TE next to the rusher)

| chip   |   rushes |   pressure |   getoff |   turn_speed |   speed_2s |
|:-------|---------:|-----------:|---------:|-------------:|-----------:|
| False  |  574.000 |      0.143 |    2.089 |        4.144 |      3.516 |
| True   |  338.000 |      0.101 |    1.826 |        3.977 |      3.425 |


Stunt = the edge and the adjacent tracked DL teammate swap lanes and the teammate moves 1+ yd outward. Checkable on 1,163 rushes (8%).

## Stunt vs not (rushes with a tracked DL teammate next to the rusher)

| stunt   |   rushes |   pressure |   getoff |   turn_speed |   speed_2s |
|:--------|---------:|-----------:|---------:|-------------:|-----------:|
| False   | 1071.000 |      0.135 |    2.114 |        4.028 |      3.387 |
| True    |   92.000 |      0.174 |    2.065 |        3.830 |      3.436 |


## Does speed still predict pressure? (landmark T = 2.0 s, player FE)

| sample                                       | feature                |   rushes |   pressure |   pp per SD | 95% CI         |     p |
|:---------------------------------------------|:-----------------------|---------:|-----------:|------------:|:---------------|------:|
| all rushes (current)                         | speed through the turn |     5061 |      0.171 |       3.501 | +2.4 to +4.6   | 0.000 |
| all rushes (current)                         | speed at 2.0 s         |    11213 |      0.133 |       6.013 | +5.2 to +6.8   | 0.000 |
| + control for TE chip status                 | speed through the turn |     5061 |      0.171 |       3.480 | +2.4 to +4.6   | 0.000 |
| + control for TE chip status                 | speed at 2.0 s         |    11213 |      0.133 |       6.012 | +5.2 to +6.9   | 0.000 |
| no scrambles                                 | speed through the turn |     4769 |      0.172 |       3.574 | +2.4 to +4.8   | 0.000 |
| no scrambles                                 | speed at 2.0 s         |    10513 |      0.134 |       6.067 | +5.2 to +6.9   | 0.000 |
| TE next to him, chipped                      | speed through the turn |      128 |      0.109 |       1.249 | -8.1 to +10.5  | 0.792 |
| TE next to him, chipped                      | speed at 2.0 s         |      310 |      0.106 |       1.742 | -1.4 to +4.9   | 0.276 |
| TE next to him, not chipped                  | speed through the turn |      189 |      0.206 |       6.479 | -3.7 to +16.6  | 0.211 |
| TE next to him, not chipped                  | speed at 2.0 s         |      476 |      0.155 |       6.634 | +2.5 to +10.8  | 0.002 |
| empty formation (no back to chip)            | speed through the turn |      529 |      0.185 |       1.709 | -2.0 to +5.4   | 0.370 |
| empty formation (no back to chip)            | speed at 2.0 s         |     1018 |      0.152 |       4.222 | +1.9 to +6.6   | 0.000 |
| DL partner tracked, stunt                    | speed through the turn |       39 |      0.308 |     -11.528 | -35.8 to +12.8 | 0.353 |
| DL partner tracked, stunt                    | speed at 2.0 s         |       71 |      0.225 |      15.761 | +5.9 to +25.6  | 0.002 |
| DL partner tracked, no stunt                 | speed through the turn |      395 |      0.200 |       9.276 | +5.8 to +12.8  | 0.000 |
| DL partner tracked, no stunt                 | speed at 2.0 s         |      887 |      0.148 |       7.028 | +4.5 to +9.5   | 0.000 |
| verified one-on-one: no stunt, no known chip | speed through the turn |      378 |      0.204 |       9.937 | +5.8 to +14.0  | 0.000 |
| verified one-on-one: no stunt, no known chip | speed at 2.0 s         |      848 |      0.152 |       7.492 | +5.0 to +10.0  | 0.000 |
| all except confirmed stunts / chips          | speed through the turn |     4894 |      0.171 |       3.663 | +2.4 to +4.9   | 0.000 |
| all except confirmed stunts / chips          | speed at 2.0 s         |    10833 |      0.133 |       6.085 | +5.2 to +6.9   | 0.000 |


## Film shortlist

Fast = top 20% speed through the turn (≥ 4.57 yd/s), slow = bottom 20% (≤ 3.52). Clean = shotgun or empty, no play action, no scramble, QB held the ball 3+ s, no confirmed TE chip or stunt. Pairs share a game, formation and situation; games where tracking can rule out stunts / chips come first. Charting sheet with blank film columns: `out/film_shortlist.csv`.

### 2025 Week 5: LAR vs SF

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status     | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:----------------|:---------------|
|         1 | 05:02        |      3 |             6 | SHOTGUN             | fast   | Byron Young    | LAR       | offense's right |         5.18 | no pressure | unknown         | no stunt       |
|         2 | 01:11        |      3 |            10 | SHOTGUN             | slow   | Byron Young    | LAR       | offense's left  |         3.32 | no pressure | unknown         | no stunt       |
|         2 | 01:11        |      3 |            10 | SHOTGUN             | fast   | Jared Verse    | LAR       | offense's right |         4.60 | no pressure | unknown         | unknown        |
|         3 | 12:00        |      1 |            10 | SHOTGUN             | slow   | Jared Verse    | LAR       | offense's left  |         3.25 | no pressure | unknown         | unknown        |
|         4 | 05:14        |      3 |             5 | EMPTY               | fast   | Byron Young    | LAR       | offense's right |         4.90 | no pressure | empty (no back) | unknown        |
|         4 | 05:14        |      3 |             5 | EMPTY               | slow   | Jared Verse    | LAR       | offense's left  |         3.47 | no pressure | empty (no back) | unknown        |
|         5 | 06:45        |      2 |             3 | SHOTGUN             | fast   | Jared Verse    | LAR       | offense's left  |         4.61 | no pressure | unknown         | unknown        |
|         5 | 06:01        |      3 |            12 | SHOTGUN             | slow   | Jared Verse    | LAR       | offense's left  |         3.31 | no pressure | unknown         | unknown        |


### 2024 Week 15: LA vs SF

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         1 | 14:15        |      3 |             9 | SHOTGUN             | slow   | Braden Fiske   | LA        | offense's right |         3.21 | no pressure | unknown       | no stunt       |
|         2 | 15:00        |      3 |             9 | SHOTGUN             | fast   | Byron Young    | LA        | offense's right |         4.81 | no pressure | unknown       | no stunt       |
|         2 | 15:00        |      3 |             9 | SHOTGUN             | fast   | Jared Verse    | LA        | offense's left  |         4.69 | pressure    | unknown       | unknown        |
|         2 | 05:41        |      3 |            11 | SHOTGUN             | fast   | Braden Fiske   | LA        | offense's left  |         4.76 | no pressure | unknown       | unknown        |


### 2025 Week 7: IND vs LAC

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         1 | 00:33        |      3 |            10 | SHOTGUN             | slow   | Tuli Tuipulotu | LAC       | offense's left  |         3.12 | no pressure | unknown       | unknown        |
|         4 | 13:46        |      3 |            15 | SHOTGUN             | slow   | Laiatu Latu    | IND       | offense's left  |         3.42 | no pressure | unknown       | unknown        |
|         4 | 03:43        |      3 |            22 | SHOTGUN             | fast   | Laiatu Latu    | IND       | offense's right |         5.18 | no pressure | TE, no chip   | no stunt       |


### 2025 Week 17: HOU vs LAC

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         1 | 13:30        |      3 |             1 | SHOTGUN             | slow   | Tuli Tuipulotu | LAC       | offense's left  |         3.38 | no pressure | unknown       | unknown        |
|         1 | 12:08        |      3 |             5 | SHOTGUN             | fast   | Will Anderson  | HOU       | offense's right |         5.18 | pressure    | TE, no chip   | unknown        |
|         1 | 05:49        |      3 |             5 | SHOTGUN             | fast   | Will Anderson  | HOU       | offense's right |         4.85 | sack        | unknown       | unknown        |
|         2 | 00:19        |      3 |            14 | SHOTGUN             | slow   | Will Anderson  | HOU       | offense's right |         3.44 | no pressure | unknown       | unknown        |
|         3 | 04:17        |      3 |             3 | SHOTGUN             | fast   | Will Anderson  | HOU       | offense's right |         5.12 | no pressure | unknown       | unknown        |
|         3 | 01:23        |      3 |             6 | SHOTGUN             | fast   | Will Anderson  | HOU       | offense's right |         4.57 | no pressure | TE, no chip   | unknown        |
|         4 | 11:16        |      3 |             9 | SHOTGUN             | fast   | Will Anderson  | HOU       | offense's right |         5.09 | pressure    | unknown       | unknown        |


### 2024 Week 17: ARI vs LA

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         1 | 04:02        |      3 |            13 | SHOTGUN             | slow   | Byron Young    | LA        | offense's right |         3.52 | no pressure | unknown       | no stunt       |
|         2 | 01:56        |      3 |             6 | SHOTGUN             | slow   | Byron Young    | LA        | offense's right |         3.17 | no pressure | unknown       | no stunt       |
|         2 | 01:56        |      3 |             6 | SHOTGUN             | fast   | Jared Verse    | LA        | offense's left  |         5.22 | pressure    | unknown       | unknown        |
|         4 | 04:44        |      2 |            10 | SHOTGUN             | fast   | Jared Verse    | LA        | offense's left  |         5.11 | no pressure | unknown       | unknown        |
|         4 | 04:44        |      2 |            10 | SHOTGUN             | slow   | Braden Fiske   | LA        | offense's right |         3.49 | no pressure | unknown       | no stunt       |


### 2025 Week 7: JAX vs LAR

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status     | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:----------------|:---------------|
|         1 | 05:18        |      3 |            13 | EMPTY               | fast   | Byron Young    | LAR       | offense's right |         5.41 | no pressure | empty (no back) | unknown        |
|         3 | 00:42        |      3 |            15 | EMPTY               | fast   | Byron Young    | LAR       | offense's right |         4.85 | no pressure | empty (no back) | unknown        |
|         3 | 00:42        |      3 |            15 | EMPTY               | slow   | Jared Verse    | LAR       | offense's left  |         3.33 | pressure    | empty (no back) | unknown        |


### 2025 Week 6: LAC vs MIA

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         2 | 01:05        |      1 |            10 | SHOTGUN             | fast   | Tuli Tuipulotu | LAC       | offense's right |         5.02 | no pressure | unknown       | unknown        |
|         2 | 00:46        |      1 |            10 | SHOTGUN             | slow   | Justin Eboigbe | LAC       | offense's left  |         3.31 | no pressure | unknown       | unknown        |
|         4 | 00:39        |      1 |            10 | SHOTGUN             | fast   | Chop Robinson  | MIA       | offense's right |         5.18 | pressure    | TE, no chip   | unknown        |


### 2025 Week 9: LAC vs TEN

|   quarter | game_clock   |   down |   yards_to_go | offense_formation   | kind   | display_name   | defense   | side            |   turn_speed | outcome     | chip_status   | stunt_status   |
|----------:|:-------------|-------:|--------------:|:--------------------|:-------|:---------------|:----------|:----------------|-------------:|:------------|:--------------|:---------------|
|         2 | 14:15        |      3 |             8 | SHOTGUN             | slow   | Jaylen Harrell | TEN       | offense's right |         3.27 | no pressure | unknown       | unknown        |
|         2 | 04:08        |      3 |            19 | SHOTGUN             | fast   | Jaylen Harrell | TEN       | offense's right |         4.67 | no pressure | TE, no chip   | unknown        |
|         4 | 09:27        |      3 |            17 | SHOTGUN             | fast   | Jaylen Harrell | TEN       | offense's right |         4.76 | no pressure | TE, no chip   | unknown        |

