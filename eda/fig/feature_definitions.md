# Feature definitions

What each measure is, how it's built, and where the code lives. Update this file when a definition changes.

**Sample:** regular-season pass rushes by DE/OLB lined up at `EDGE`, 2023–25: 13,966 rushes, 56 players. Player-level
results use the 30 players with 100+ rushes.

**Conventions:** tracking is 10 frames per second, and t = 0 is the snap. Speeds are in yd/s. "z" means standardized
(mean 0, SD 1).

**How the pieces fit:** Combine (10-yd split, bend drills) → how he moves (get-off, sustained speed, Edge Speed Score)
→ threat to the QB (xP rise, pressure).

---

## How he moves

### Get-off
His speed 0.5 s after the snap. One value per rush.
Column: `speed_0p5` (`01_features.py`). Adjusted version: `getoff_adj`.

### Sustained speed
His average speed from 0.5 s to 2.0 s after the snap, using only frames past the line of scrimmage. It stops early if
the play ends or pressure happens before 2.0 s. A rush needs at least 3 frames (0.3 s), which covers 99.6% of rushes.
Column: `sustained_speed` (`common.rush_sustained`). Adjusted version: `sustained_adj`.

It's an average speed, not a literal measure of speed lost from peak. It replaced turn speed because turn speed only
exists on rushes where he reached the corner, which are mostly reps he was already winning.

### Down-and-distance adjustment
Applied to get-off and sustained speed on every rush, because rushers run faster on passing downs and players differ
in how often they play them. Code: `common.rush_speed_adj`.

1. Each rush falls into one of 12 situations: down (1, 2, 3+) by yards to go (1–3, 4–6, 7–10, 11+).
2. Fit by OLS, separately for each speed: `speed = player intercept + situation effect + error`, with 1st & 7–10 as
   the baseline. The player intercepts make the situation effects within-player.
3. Subtract each rush's situation effect, centered so the overall average doesn't change.

A player's average adjusted speed equals his intercept plus a constant. Play action is not adjusted for.

### Edge Speed Score
One number per player (100+ rushes). Code: `08_speed_score.py`.

1. Average `getoff_adj` and `sustained_adj` across his rushes.
2. Shrink each average toward the group mean by n / (n + k), where k = within-player variance ÷ true between-player
   variance (about 7 rushes).
3. z-score each across the 30 players and average the two with equal weight.
4. Rescale so 50 = average and 10 points = 1 SD.

It contains no xP or pressure, so comparing it to them isn't circular. It's a ranking of speed, not overall pass-rush
ability.

**Leaderboard cutoff:** the score is computed for all 30 players with 100+ rushes, and the correlations and Combine
analysis use all 30. The leaderboard (fig10) shows only players with 200+ rushes (19 players), because below that a rank
can hinge on a game or two. Jack Sawyer (127 rushes, 2nd among the 30) had 40% of his rushes in two games, and resampling
by game puts his rank anywhere from 1st to 16th. Shrinkage doesn't fix this, since it only accounts for rush-to-rush
noise.

---

## Threat to the QB

### Pressure
The headline outcome. The NFL's label for whether the rusher generated pressure (`time_to_pressure` is not missing). It's computed with the
real QB location. Player level: pressure rate = share of his rushes with pressure.

### Ghost QB
Our estimate of where the untracked QB is at each moment. Code: `04_ghost_qb.py`.

- **Inputs:** only things defenders can't change after the snap: formation, receiver alignment, down, distance, field
  position, where tracked players line up at the snap, and time since the snap.
- **Training targets:** sack locations, and pressure locations pushed about 2 yd further along the rusher's path.
- **Seasons are held out in a nested way,** so no season's own pressures shape its ghost QB.
- **Limitation:** it can't follow a QB who leaves the pocket.

### Expected pressure (xP)
A LightGBM estimate, frame by frame, of the chance this rusher creates pressure in the next 1.0 s. It uses his position
and motion relative to the ghost QB plus STRAIN-style inputs, and it's scored on held-out seasons. Frames start 0.5 s
after the snap. Think of it as threat to the pocket. Code: `04_ghost_qb.py`, loaded by `common.load_xp`.

### 3-second cap
Player measures built on the ghost QB (peak xP, xP rise, STRAIN) use only the first 3.0 s of a rush, because the real
QB has often moved by then. `common.DEAD_AFTER`.

### xP rise
How quickly he makes the pocket dangerous. Supporting evidence only: it comes from our own model, so pressure rate is
the headline outcome. On each rush, take the largest gain in xP over any
1.0 s window in the first 3 s (xP before 0.5 s counts as 0). Player level: average across rushes, shown in percentage
points. Column: `xp_rise` (`common.rush_xp`).

### Peak xP
The highest xP he reaches in the first 3 s of a rush, averaged across rushes. Nearly the same as xP rise at the player
level. Column: `peak_xp` (`common.rush_xp`).

### STRAIN (benchmark)
From Nguyen, Yurko & Matthews (2023): closing speed toward the QB ÷ distance to the QB. We measure it against the ghost
QB, floor distance at 1 yd, and smooth over 0.5 s. Player level: average over every frame in the first 3 s. Used to
check xP against a published metric. Column: `strain_ghost` (`05_strain.py`).

---

## Combine and draft

### 10-yd split
His official 10-yd split, z-scored within draft year with the sign flipped so higher = faster. Available for 21 of the
30 players. Column: `ten_yd_split_z` (`06_player_combine.py`).

### Bend drill score
From tracking in the hoop, pass rush and body control drills. Code: `06_player_combine.py`.

1. Turning frames are those at 2+ yd/s with a heading change of 20°/s or more.
2. Bend = 90th percentile of lateral acceleration on those frames, for each attempt.
3. z-score within draft year and drill, then average by player and drill (`hoop`, `pass_rush_drill`, `body_control`).
4. `combine_bend` is the average of the drills he ran.

### Drill arc speed
Same turning frames as the bend score. `*_arc_speed` is mean speed and `*_arc_min` is minimum speed, each z-scored the
same way. `combine_arc_speed` averages the drills. Exploratory only.

### Draft position
−log(overall pick) in the correlation grid, so earlier picks are higher.

---

## Used in rush-level tests, not in the score

| Measure | Definition | Column |
|---|---|---|
| Turn speed | Average speed on turning frames in the first 2.0 s, on rushes still alive at 2.0 s. Turning frame: past the line, 3+ yd/s, bending inside at 20°/s or more. Needs 3+ frames, so 36% of rushes have one. | `L2.0_turn_speed` |
| Game bend | 90th percentile of lateral acceleration (inward only) on frames past the line at 3+ yd/s, first 2.0 s. | `L2.0_bend_p90` |
| Turn tightness | 90th percentile of curvature on turning frames. | `L2.0_tight_kappa` |
| Landmark design | Measure features only up to T (1.5, 2.0 or 2.5 s), on rushes still alive at T, so features come before the outcome. | `L{T}_*` |

**Retired:** Rush Threat Score (average of z(STRAIN) and z(peak xP)). It correlated 0.96 with both and has been removed
from the code.
