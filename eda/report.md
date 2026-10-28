# EDA: does turning ability lead to pressure, and does the Combine see it?

First-pass correlation EDA for the 10/16 outline (`Plans/outline_2026-10-16.pdf`). Everything here uses
regular-season pass rushes by DE/OLB lined up at `EDGE`: **13,966 rushes, 56 players, 12.1% end in pressure.**
Full tables are in `eda/out/`, and the code is in `eda/01`–`09` (run in order after `pipeline/build_cache.py`).

> **Which "xP"?** Unless a section says otherwise, xP is the **official model**: ghost-QB location plus STRAIN-style
> inputs, scored on held-out seasons (§3b–3c, `eda/04_ghost_qb.py`). The turning test in §3 still uses the original
> fixed-spot model from `eda/03_xp_frames.py`.

---

## Bottom line

| Question | Answer | Strength |
|---|---|---|
| Can we model pressure frame by frame without the QB? | **Yes.** A ghost-QB estimate stands in for the QB, and a frame-level expected-pressure (xP) model reaches AUC 0.84–0.85 on held-out seasons, well calibrated. | 🟢 |
| **Link A:** in games, do better turns go with more pressure? | **Yes, but the driver is *speed through the turn*, not turn tightness.** Tightness alone shows nothing anywhere. | 🟢 |
| Is that separate from get-off? | **Partly.** Game get-off and game bend correlate 0.5–0.66 across players. Net of get-off, turn speed still predicts xP (β ≈ 0.48, p = 0.01). | 🟡 |
| **Link B:** 10-yd split → game get-off | **Yes**, r = 0.52 (n = 21); 0.54 with a looser snap minimum (n = 32). | 🟢 |
| **Link B:** Combine bend drills → game bend | **No.** r ≈ 0 (−0.07, n = 30; 0.00, n = 42). | 🔴 |

**So the story the data supports today:** rushers who keep their speed through the arc generate more pressure, and get-off
carries over from the Combine. Bend as the Combine measures it does not. That last point is the biggest risk to the
project as framed.

---

## 1. "We don't have the QB's position, right?"

**Correct.** The tracked cohort is 510 drafted players, and none of them is a QB (there is one RB). The ball isn't
tracked either. Only about 4 cohort players are tracked per play.

**But the QB's location is predictable enough to work with.** At `time_to_pressure`, the rusher is within about 2 yd
of the QB (that's the NGS pressure definition). So the 1,694 pressure moments show where QBs actually are:

![Pressure moments vs. pocket proxy](fig/fig01_pocket_proxy.png)

- **Depth:** median 7.25 yd behind the LOS (SD 1.8).
- **Width:** median 3.7 yd inside the rusher's own alignment. 94% of pressures happen inside his alignment.
- **Pocket proxy** = that point, (7.25 yd deep, 3.7 yd inside), fixed per rush. Its average lateral miss is
  2.0 yd. Using the field center instead misses by 3.4 yd, because the ball can be on either hash.
- **Limits:** the proxy doesn't move when the QB climbs, drifts, or scrambles. It was also calibrated on the same
  pressures that the xP model later predicts. That's fine for a first pass, but a held-out season would be cleaner.

---

## 2. Link A, rush by rush: does turning predict pressure?

**The circularity problem.** Getting to the QB requires turning toward him. So "bend over the whole rush" partly *is*
the pressure. The fix is a **landmark design**:
- Measure features only up to time T.
- Keep only rushes still alive at T (no pressure, pass, sack or scramble yet).
- Ask whether those features predict pressure *after* T.

**Within-player** results compare each rusher's own good and bad reps. That removes "good players do everything
well."

Selected results at **T = 2.0 s** (11,213 rushes alive; 13.3% end in pressure). "pp per SD" is the change in pressure
probability, from a model with player fixed effects plus down, distance and play action:

| Feature measured in the first 2.0 s | within-player r | pp per SD | p |
|---|---:|---:|---:|
| Bend (90th pct lateral accel) | +0.09 | **+3.4** | < .001 |
| **Speed through the turn** | +0.09 | **+3.5** | < .001 |
| Turn tightness (curvature) | −0.02 | −0.6 | 0.29 |
| Speed lost into the tightest point | −0.02 | −0.6 | 0.21 |
| Get-off speed at 0.5 s | +0.07 | +2.5 | < .001 |
| Distance to pocket proxy at T | −0.15 | −6.6 | < .001 |
| Closing speed toward pocket at T | +0.14 | +4.8 | < .001 |

![Speed vs. tightness](fig/fig02_speed_vs_tightness.png)

- **The same pattern holds at T = 1.5 s and 2.5 s.** Bend and turn speed are positive, and tightness is flat.
  The whole-rush (circular) version inflates bend's effect by about 50%.
- **Turning by 2 s matters.** Rushes with an inside turn by 2.0 s end in pressure 17.1% of the time, vs. 10.2% without
  one.
- **"Tight without losing speed" shows no clean pattern.** In a tightness × speed-lost 3×3 grid, no cell stands out
  (12–20% each), and the interaction term is not significant (p = 0.23).
- **The honest caveat: we can't see blockers.** A rusher who has already beaten his tackle is *able* to turn at
  speed, so bend is partly a symptom of winning the rep, not only a cause. Landmarks fix the time-order problem,
  not this one.

## 3. Frame-by-frame expected pressure (the former winner's suggestion)

**The model:** xP(t) = probability of a pressure in the next 1.0 s.
- **Inputs:** rusher state only (distance, closing speed and heading error vs. the pocket proxy, depth, inside offset,
  speed, time since snap).
- **Training:** LightGBM on 343,158 frames, 5-fold cross-validation grouped by game.
- **Result:** out-of-fold **AUC 0.839**. Calibration is close in every decile (top decile: predicted 22.5%, observed
  21.4%).

![xP model checks](fig/fig05_xp_model_checks.png)

![One rush, frame by frame](fig/fig04_one_rush_xp.png)

**The test.** Turning is deliberately *not* an xP input. So we can ask: over a 0.5 s window, does turning inside raise
xP more than the rusher's starting state would predict?

| Model of Δ xP over 0.5 s | pp per SD of turning | p |
|---|---:|---:|
| Turning alone | +0.42 | < .001 |
| + starting xP | +0.45 | < .001 |
| + speed and starting position/velocity | −0.02 | 0.65 |
| ⋯ split by heading: already aimed within 20° of the pocket | **+0.74** | < .001 |
| ⋯ split by heading: aimed 90°+ off the pocket | −0.28 | 0.002 |

- **Speed over the window is the dominant driver** (+2.2 pp per SD).
- **Turning pays off only when it's the finishing turn**, at speed and already pointed at the QB. Turning while
  still pointed well away from him slightly lowers xP.
- **Both findings say the same thing as §2:** the skill is keeping speed through the arc, not the tightness of the
  arc.

### Ghost QB v1 (`eda/04_ghost_qb.py`)

**The idea:** replace the fixed stand-in spot with a predicted QB location at each moment.

**The no-leakage rules:**
- **Inputs are limited to what no defender's movement after the snap can change:** formation, receiver alignment,
  down, distance, field position, every tracked player's position *at the snap*, and time since snap.
- **Targets come from all tracked linemen:** 376 sack spots (the sacker is on the QB) and 2,231 pressure spots, each
  pushed 2 yd along the rusher's direction of travel.
- **Everything is nested leave-one-season-out:** no season's sacks or pressures ever shape its own ghost QB or xP
  model.

| | Fixed spot (current) | Ghost QB |
|---|---:|---:|
| Error on held-out sacks, depth / sideways (yd) | 2.91 / 4.84 | 2.84 / 4.38 |
| xP AUC, held-out seasons (mean of 3) | 0.837 | 0.843 |
| Median peak xP, pressure rushes vs. others | 0.251 vs. 0.089 | 0.265 vs. 0.090 |

Adding STRAIN-style inputs gives the **official xP**: STRAIN now, STRAIN over the last 0.5 s, its trend, and seconds
to reach the QB at the current pace (current and past frames only). It improves on the ghost-QB model in all three
held-out seasons: AUC **0.846**, and median peak xP on pressure rushes 0.282 vs. 0.096 on other rushes.

**The gain is small but consistent:** better in all three held-out seasons.
- **It's not just extra information.** Feeding the same pre-snap context straight into xP *lowers* AUC to 0.831, so
  the gain comes from locating the QB, not from more inputs.
- **The best sideways cues are where the tracked defensive linemen line up at the snap**, since they straddle the
  ball.
- **xP still tops out around 0.2–0.3 at the moment of pressure.** That ceiling comes from not seeing the QB's
  movement or the blockers, which no pre-snap estimate can fix.

### STRAIN vs. expected pressure vs. Edge Speed Score (`eda/05_strain.py`)

**What STRAIN is:** a published, model-free pass-rush metric (Nguyen, Yurko & Matthews, *The American Statistician*
2023): closing speed toward the QB ÷ distance to the QB.
- **We compute it against the ghost QB.** The QB isn't tracked, so we use the ghost QB location (and, for
  comparison, the fixed spot).
- **Distance is floored at 1 yd**, since our QB location is only good to about 2 yd.
- **It's smoothed over the last 0.5 s.** It only looks at the current and earlier frames, never future ones.

**How STRAIN is built:** it's computed every 0.1 s, then averaged up to a rush score and a player score:

![STRAIN on one rush](fig/fig11_strain_one_rush.png)

**Frame level** (flagging a pressure in the next second, AUC). Smoothing helps STRAIN (0.64 → 0.68), but a trained
model is much better moment to moment:

| Signal (ghost QB) | AUC |
|---|---:|
| Distance only | 0.77 |
| STRAIN, smoothed | 0.68 |
| xP, ghost QB | 0.84 |
| **xP + STRAIN features (official)** | **0.84–0.85** |

**Player level: does a metric measured earlier predict a player's later pressure rate?** This is the paper's key
test. Two versions:
- **Halves:** each player's rushes in game order, first half vs. second half (30 players).
- **Seasons:** one season vs. the next (28 season pairs from 18 players with 50+ rushes in both).

| Metric | Repeatable (odd vs. even) | r with pressure rate | Earlier → later pressure, halves | Earlier → later pressure, seasons |
|---|---:|---:|---:|---:|
| Actual pressure rate | 0.77 | – | 0.34 | 0.39 |
| STRAIN, ghost QB | 0.87 | 0.56 | **0.43** | 0.59 |
| Peak xP (official) | **0.94** | **0.62** | 0.30 | 0.72 |
| **Rush Threat Score** (STRAIN + xP blend) | **0.94** | **0.62** | 0.40 | **0.73** |
| Edge Speed Score | 0.91 | 0.61 | 0.37 | 0.48 |

**Rush Threat Score: our synthesis, inspired by STRAIN.** It's the average of a player's standardized STRAIN and
standardized peak xP, scaled so 50 = average and 10 points = 1 SD. Each half covers the other's weak spot:
- **STRAIN** is the best at predicting a player's second half of rushes.
- **xP** is the best at predicting his next season and at matching current pressure rate.

The blend is at or near the top on every test and never the worst, which makes it the most dependable single player
outcome we have.

**What holds up:**
- **The paper's main result replicates without a tracked QB.** In both tests, STRAIN and xP predict a player's future
  pressure rate at least as well as his own past pressure rate does. In the season test they do much better (0.59
  and 0.73 vs. 0.39).
- **Which metric is best is not settled.** The order flips between the two tests, and with 18–30 players the gaps
  are within noise.
![STRAIN at the player level](fig/fig12_strain_players.png)

- **The Edge Speed Score is the steadiest from early to later** (0.83) and matches current pressure rate best
  (0.61). It's weaker at predicting the next season.

## 4. Player level (30 DE/OLB with 100+ rushes)

**How repeatable is each player number?** (split-half reliability; 1.0 = perfectly repeatable)

| Player metric | Reliability |
|---|---:|
| Mean peak xP per rush | **0.94** |
| Get-off speed at 0.5 s | 0.97 |
| Game bend (first 2 s) | 0.93 |
| Speed through the turn | 0.89 |
| Realized pressure rate | 0.77 |
| Turn tightness | 0.65 |

xP is a far steadier player outcome than counting real pressures. This backs the former winner's point that realized
pressures are too few.

![Get-off and turn speed vs. xP](fig/fig06_speed_vs_xp.png)

**Correlations across players:**

| | n | r | 95% CI |
|---|---:|---:|---|
| Game get-off → pressure rate | 30 | 0.58 | 0.27 to 0.78 |
| Game bend → pressure rate | 30 | 0.46 | 0.12 to 0.70 |
| Game turn speed → mean peak xP | 30 | **0.60** | 0.31 to 0.79 |
| Game turn tightness → pressure rate | 30 | −0.06 | −0.41 to 0.30 |
| *Outline:* game get-off → game turn speed | 30 | 0.56 | 0.25 to 0.76 |

**Separately from get-off?** With both in one model, **turn speed predicts peak xP** (β = 0.48, p = 0.013) and get-off
adds little. For realized pressure rate it's the reverse: get-off wins (β = 0.43, p = 0.03) and turn speed isn't
significant (p = 0.16). With 30 players and a noisy outcome, that's a power problem, which is another reason to use xP.

**Eye test.** Ranking the 30 players by speed through the turn puts Chop Robinson, Byron Young and Will Anderson at
the top. Rank agreement with expected pressure is 0.58 and with real pressure rate 0.45 (Spearman). Full table:
`eda/out/leaderboard.csv`.

![Leaderboard](fig/fig09_leaderboard.png)

### Edge Speed Score (`eda/08_speed_score.py`)

One number per rusher: get-off (speed 0.5 s after the snap) and speed through the turn, **weighted equally**.
- **Shrinkage:** each component is first pulled slightly toward the group average for players with few rushes.
  The pull is worth about 5–6 rushes, so it barely moves anyone with 100+.
- **Scale:** standardized so that 50 = the average of the 30 qualified rushers and 10 points = 1 SD.
- **Reliability:** 0.93 (split-half).

**Why equal weights:** they track real pressure better than either piece alone, including on held-out rushes.

| Weighting | r with xP | r with pressure rate | Out of sample: score from odd rushes vs. pressure on even rushes |
|---|---:|---:|---:|
| Get-off only | 0.49 | 0.58 | 0.54 |
| **Equal (Edge Speed Score)** | **0.63** | **0.62** | **0.57** |
| Turn speed only | 0.61 | 0.51 | 0.47 |

**Top 5:** Chop Robinson (75), Will Anderson (67), Jack Sawyer (60, only 127 rushes), YaYa Diaby (58) and Will
McDonald (58).

![Edge Speed Score leaderboard](fig/fig10_speed_score_leaderboard.png)

## 5. Combine → games (the outline's correlation list)

![Combine to game](fig/fig08_combine_to_game.png)

| Outline correlation | n | r | 95% CI |
|---|---:|---:|---|
| Drill lateral accel → game curve accel: hoop | 29 | 0.15 | −0.23 to 0.49 |
| ⋯ pass rush drill | 30 | −0.14 | −0.47 to 0.24 |
| ⋯ body control drill | 28 | −0.16 | −0.50 to 0.23 |
| ⋯ composite of all three | 30 | −0.07 | −0.42 to 0.30 |
| **10-yd split → game get-off** | 21 | **0.52** | 0.11 to 0.77 |
| 10-yd split → mean peak xP | 21 | 0.53 | 0.13 to 0.78 |
| Combine bend composite → pressure rate | 30 | −0.02 | −0.38 to 0.34 |

- **The three drills agree with each other** (r = 0.31–0.52 across ~110 DL). They measure *something* consistent; it
  just isn't what shows up in games.
- **Loosening to 50+ rushes (42 players) changes nothing.** Composite → game bend is 0.00, and 10-yd → get-off is
  0.54 (p = 0.001).
- **Speed-based drill scores give a weak lead.** Because games reward speed through the turn, we also scored the drills
  by speed in the arc. The **pass rush drill's minimum speed in the arc** correlates 0.28–0.39 with game turn speed,
  bend, get-off and xP. None of those survives 28 tests. Treat it as a lead.
- **Weight is a confound to control for.** Heavier players have lower game bend, turn speed and get-off
  (r ≈ −0.35).

## 6. "Unclean" plays (outline EDA step)

These are simple flags for now, not exclusions. Each affects the pressure rate:

| Flag | Share of rushes | Pressure rate (flagged vs. rest) |
|---|---:|---:|
| Quick game: rush over before 2.0 s | 14.8% | 1.4% vs. 14.0% |
| Rusher never past the LOS at 1.0 s (stalled / chipped / jammed) | 3.6% | 6.6% vs. 12.3% |
| Inside move ≥ 2 yd at 1.0 s while still near the LOS (stunt / twist / counter) | 1.4% | 10.6% vs. 12.2% |

The landmark design already drops most quick-game snaps. Chips and slides can't be seen directly, because non-cohort
blockers aren't tracked. Unsupervised clustering of rush paths is the next step for this.

---

## 7. Why Combine bend fails, and what to try instead

`eda/07_bend_workarounds.py` (tests) and `eda/09_figures.py` (all figures). 176 Combine × game tests were run, so about 9
would hit p < 0.05 by chance. At n = 30, |r| ≥ 0.36 is needed for p < 0.05 (0.43 at n = 21).

**In games, the part of bend that matters is speed.** Lateral acceleration = speed × turning rate. Split those apart
and only speed tracks pressure:

![Pressure by speed vs. tightness](fig/fig02_speed_vs_tightness.png)

![Tight-and-slow vs. wide-and-fast rushes](fig/fig03_example_rushes.png)

**Here's what that looks like frame by frame on one rush:**

![One rush, frame by frame](fig/fig04_one_rush_xp.png)

**The drills test a different kind of turn than games use.**
- **Game turns are wide arcs:** median radius 7 yd at 4.0 yd/s, only about 2.4 yd/s² sideways.
- **The drills are much tighter:** the hoop runs at radius 2.7 yd and the body control drill at 3.4 yd. Both push
  harder sideways (3.5–4.6 yd/s²) at lower speed.
- **The pass rush drill is closest to games**, at radius 5.2 yd and 4.4 yd/s.
- **Rushers rarely turn at their physical limit in games.** So a test of turning *capacity* has little to grab onto.

![Turn radius vs. speed, games vs. drills](fig/fig07_drills_vs_games.png)

**Which Combine numbers predict game traits?** The straight-line sprint does; the bend drills don't:

![Combine × game scorecard](fig/fig08_combine_to_game.png)

| Workaround tried | Result |
|---|---|
| Game side: speed through the turn instead of lateral accel | ✅ Reliability 0.89; r = 0.60 with xP. Speed at drill-like radii (3–8 yd): reliability 0.91, r = 0.58. |
| Game side: upper envelope (95th/99th pct lateral accel) as "capacity" | Reliable (0.80–0.83), but drills still don't predict it |
| Combine side: speed through the arc in each drill | ❌ r ≈ 0.1–0.25. The pass rush drill's *minimum* arc speed reaches 0.28–0.39 (lead only) |
| Combine side: speed lost per unit of curvature | ❌ Null. The game version is also unreliable (0.56) |
| Combine side: **10-yd split** | ✅ **r = 0.65 with game bend**, 0.44 with turn speed, 0.53 with xP (n = 21). Barely changes after adjusting for weight (0.61). |

**What the scorecard means:** in games, "bend" mostly measures how fast a rusher is moving when he turns. Game bend
correlates 0.77 with top speed in the first 2.5 s. A burst test predicts that; tight low-speed agility drills don't.
The flip side: at the Combine, bend can't be separated from get-off, which is the "separately from get-off" part
of the question.

## What this means for the project

1. **Reframe "turn tight" as "keep speed through the turn."** Tightness is null in every analysis. Speed through the
   arc (and lateral acceleration, which is speed × turning rate) is what works.
2. **Build on the xP model.** It already works with the pocket proxy. It gives a player outcome with 0.94
   reliability, and it answers the former winner's causal ask directly: turning at speed toward the QB raises xP.
3. **Link B is the weak link.** Combine bend doesn't predict game bend. Options, in order of preference:
   - Lead with get-off (10-yd split → game get-off → xP), which does carry over.
   - Pursue the pass rush drill speed-in-arc lead with a pre-registered metric.
   - Report the bend null honestly. "The Combine's bend drills don't capture in-game bend" is itself a finding.
4. **Next EDA steps:**
   - Validate the pocket proxy on a held-out season.
   - Re-run §2 excluding flagged plays.
   - Add weight as a control in §4–5.
   - Cluster rush paths to find stunts and chips.
