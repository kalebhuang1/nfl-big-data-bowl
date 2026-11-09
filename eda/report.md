# Project notes: edge rushers, get-off and sustained speed, and the Combine

The running record of what we've built and found, and the numbers we'll need for the writeup. Every feature is defined in `eda/fig/feature_definitions.md`. Full tables are
in `eda/out/`, figures in `eda/fig/`, and code in `eda/01`–`10` (run in order after `pipeline/build_cache.py`).

**Sample:** regular-season pass rushes by DE/OLB lined up at `EDGE`, 2023–25. That's 13,966 rushes from
56 players; 12.1% end in pressure. Player-level results use the 30 players with 100+ rushes.

---

## The story in five lines

1. **We can model pressure frame by frame without tracking the QB.** A leakage-safe "ghost QB" stands in for him,
   and expected pressure (xP) scores AUC 0.85 on held-out seasons.
2. **Edge rushers get pressure through a quick get-off and keeping their speed after the snap.** Get-off (speed at
   0.5 s) plus sustained speed (0.5–2.0 s, every rush) form the **Edge Speed Score**, which tracks how fast a rusher
   threatens the pocket (xP rise, r = 0.69) and his pressure rate (0.56). Both speeds are adjusted for down and distance.
4. **The Combine's 10-yd split carries over to games** across 60 DL, adds information beyond draft position, and
   reaches xP rise mostly *through* game movement (67%). **The bend drills don't carry over** (r ≈ 0).
5. **Coaching takeaway (null result):** the drills test tight, slow turns. Game turns are wide arcs taken at speed.
   So bend-drill scores shouldn't be read as in-game bend.

---

## What we built

| Piece | What it is | Script |
|---|---|---|
| **Landmark design** | Measure features only up to T (1.5 / 2.0 / 2.5 s), on rushes still alive at T, and predict pressure *after* T. This avoids the circularity where turning toward the QB partly *is* the pressure. Models use player fixed effects plus down, distance and play action, with SEs clustered by player. | `02` |
| **Ghost QB** | Predicted QB location at each moment. Inputs are only things defenders can't change after the snap: formation, receiver alignment, down/distance/field position, where tracked players line up at the snap, and time since snap. Trained on sack spots, plus pressure spots shifted 2 yd ahead, from all tracked DL. Seasons are held out in a nested way, so no season's own pressures shape its ghost QB. | `04` |
| **xP (official)** | LightGBM probability of pressure in the next 1.0 s. Inputs: the rusher's position and motion relative to the ghost QB, plus STRAIN features. Scored on held-out seasons. | `04` |
| **STRAIN** | Nguyen, Yurko & Matthews (2023): closing speed ÷ distance to the QB, computed against the ghost QB. Distance is floored at 1 yd and the value is smoothed over the last 0.5 s. | `05` |
| **Rush Threat Score** | Our synthesis inspired by STRAIN: the average of z(STRAIN) and z(peak xP), on a 50 ± 10 scale. | `05` |
| **Combine link** | 10-yd split → game get-off for all DL, out-of-sample comparison against draft position, and mediation (Combine → movement → pressure) with bootstrap CIs. | `10` |
| **Edge Speed Score** | Equal-weight get-off (speed at 0.5 s) + sustained speed (mean speed from 0.5 to 2.0 s past the LOS, every rush; `common.rush_sustained`), both adjusted for down and distance (`common.rush_speed_adj`). Each is shrunk toward the group mean by about 7 rushes, then scaled to 50 ± 10. | `08` |

Turn speed (used in the rush-level landmark tests, no longer in the score) is the *average speed during the turning frames* (heading change ≥ 20°/s inside, at ≥ 3 yd/s, past the
LOS), not top speed.

---

## Key numbers

### xP and the ghost QB

| Model | AUC (held-out seasons) |
|---|---:|
| Fixed QB spot (7.25 yd deep, 3.7 yd inside the rusher) | 0.837 |
| Ghost QB | 0.843 |
| **Ghost QB + STRAIN features (official)** | **0.846** |
| STRAIN alone, smoothed | 0.68 |

- **xP is reliable in the first 3 s and weaker after:** AUC 0.86 for frames up to 3 s vs. 0.72 after, because
  the real QB has often moved away from the ghost QB's spot by then. This is why player measures stop at 3 s.
- **Pre-snap context alone doesn't help.** Feeding it straight into xP lowers AUC to 0.831, so the gain comes from
  locating the QB.
- **xP tops out around 0.2–0.3 at the moment of pressure.** It's calibrated; the cap comes from not seeing the QB
  or the blockers. (NGS's model, which does have the QB, reaches about 0.94.) Explain this in the writeup.
- **Known artifact:** the ghost-QB depth is flat before about 1.7 s, because only 2.3% of pressures happen that
  early. It's shaded in fig01.

### Rush by rush (landmark T = 2.0 s, 11,213 rushes, within-player)

| Feature in first 2.0 s | pp of pressure per SD | p |
|---|---:|---:|
| **Speed through the turn** | **+3.5** | < .001 |
| Bend (90th pct lateral accel) | +3.4 | < .001 |
| Get-off (speed at 0.5 s) | +2.5 | < .001 |
| Turn tightness (curvature) | −0.6 | 0.29 |

- **The same pattern holds at T = 1.5 and 2.5 s.** Tight-without-losing-speed shows no interaction (p = 0.23).
- **Frame by frame, turning raises xP only when it's the finishing turn,** at speed and aimed within 20° of the
  QB (+0.74 pp/SD). Turning while aimed well off the QB slightly lowers xP. This test used the fixed-spot xP from
  `03`.

### Player level (30 players)

| | r |
|---|---:|
| Turn speed → peak xP | **0.61** |
| Get-off → pressure rate | 0.58 |
| Turn tightness → pressure rate | −0.06 |
| Get-off ↔ turn speed | 0.56 |
| Turn speed → peak xP, controlling for get-off | β = 0.48, p = 0.011 |

**Do metrics predict a player's *later* pressure rate?** This is STRAIN's validation test.

| Metric | Repeatability | r with pressure rate | First half → second half | Season → next season |
|---|---:|---:|---:|---:|
| Past pressure rate | 0.77 | – | 0.34 | 0.39 |
| STRAIN | 0.94 | **0.72** | **0.48** | 0.58 |
| Peak xP | **0.95** | 0.65 | 0.34 | **0.74** |
| **Rush Threat Score** | **0.95** | **0.72** | 0.44 | 0.73 |
| **Edge Speed Score** | 0.95 | 0.56 | 0.33 | 0.41 |

**Player measures built on the ghost QB (xP, STRAIN) use only the first 3.0 s of each rush** (`DEAD_AFTER` in
`common.py`). The median time to throw is 2.8 s, 14.5% of rushes peaked after 3 s, and by then the real QB has often
left the ghost QB's spot. The cutoff improved every test, most of all STRAIN (r with pressure rate 0.56 → 0.72).
We also tested how *quickly* xP rises (the biggest 1-second gain, and time to reach 10% / 15%). At the player level
these correlate 0.98–1.00 with peak xP, so they measure the same thing: the rushers who threaten the QB most are the
ones who get there fastest. The earliest slope (xP gain from 0.5 to 1.0 s, as xP starts at 0.5 s) does track get-off
more closely (r = 0.66 vs. 0.50 for peak xP), but it predicts pressure less well (0.58 vs. 0.65): at 1.0 s, 77% of
rushes are still under 2% xP, so it mostly restates get-off, which the Edge Speed Score already measures directly.

The halves test has 30 players, and the seasons test has 28 season pairs from 18 players. STRAIN, xP and Rush Threat
beat past pressure rate at predicting future pressure on the seasons test. The Edge Speed Score, once adjusted for down
and distance, roughly ties it (halves 0.33 vs. 0.34; seasons 0.41 vs. 0.39), so don't claim it beats past pressure. The
ranking between metrics shifts across tests and is within noise.

**Edge Speed Score:**
- **Why sustained speed, not turn speed (compared before the down-and-distance adjustment):** turn speed only exists on rushes where the rusher got to the corner (36%
  of rushes), which are mostly reps he was already winning. At the player level, how *often* he turns predicted
  pressure as well as how fast (0.55 vs. 0.50), and turn speed lost significance once turn frequency was controlled.
  Sustained speed uses every rush and beats the turn-speed score on every check: xP rise 0.71 vs. 0.63, out-of-sample
  pressure 0.59 vs. 0.57, reliability 0.96 vs. 0.93, 10-yd split 0.62 vs. 0.56. Rankings barely change (ρ = 0.95).
- **Rush level, no selection:** speed past the LOS on every rush alive at 2.0 s gives +4.8 pp/SD (vs. +3.5 for turn
  speed on turning rushes), and +3.3 even on rushes that never turned.
- **Down and distance:** usage varies (3rd-and-7+ is 3% to 37% of a player's rushes), and rushers are faster on passing
  downs: relative to 1st & 7–10, +0.33 get-off and +0.52 sustained on 3rd & 7–10, but +0.20 and +0.27 on 3rd & 1–3. The
  effects come from a regression with player intercepts, so better rushers playing more 3rd downs doesn't inflate them
  (a simple difference in averages overstates them by about 10%). Adjusting lowers r with pressure rate from 0.63 to
  0.56 and xP rise from 0.71 to 0.69; r with the unadjusted score is 0.98. Passing-down specialists had been getting
  credit for their situation. Play action is not adjusted for: it's a larger effect (−0.47 get-off, −0.78 sustained), but
  controlling for it weakens the link to pressure (0.51) and lifts Burch to 8th.
- **Equal weights:** out-of-sample r = 0.55 with pressure rate, vs. 0.50 for get-off alone and 0.47 for sustained
  speed alone.
- **Leaderboard (fig10) shows 200+ rushes only (19 players).** Top 5: Chop Robinson, Will Anderson, YaYa Diaby, Jared
  Verse, Lukas Van Ness. Correlations and the Combine analysis still use all 30. Below 200 rushes a rank can hinge on a
  game or two: Jack Sawyer (127 rushes) ranks 2nd of 30, but 40% of his rushes came in two games, and resampling by game
  puts him anywhere from 1st to 16th. Among the 19: r = 0.67 with pressure rate, 0.72 with xP rise.
- **Fast but not converting:** among all 30, Nic Scourton (8th, 20th in pressure) and Lukas Van Ness (6th, 16th). Speed is necessary,
  not sufficient. **Jordan Burch** is the reverse case for xP rise: his spikes come disproportionately on play
  action / heavy sets and convert to pressure half as often as other edges' (ghost-QB artifact; check film).

### Combine → games

| | n | r |
|---|---:|---:|
| **10-yd split → game get-off (adjusted for down and distance)** | 21 | **0.50** |
| 10-yd split → game bend | 21 | 0.65 |
| **10-yd split → sustained speed (adjusted)** | 21 | **0.55** |
| 10-yd split → Edge Speed Score | 21 | 0.60 |
| 10-yd split → xP rise | 21 | 0.52 |
| Bend drill composite (hoop / pass rush / body control) → game bend | 30 | −0.07 |
| Bend drill composite → pressure rate | 30 | −0.02 |

**Strengthened version (`10`):** all DL with 50+ rushes, n = 60.

- **10-yd split → game get-off: r = 0.40 (95% CI 0.17–0.59), comparing each player within his position.** It holds
  after controlling for weight (β = 0.39, p = 0.03).
  - The pooled r of 0.67 is inflated, because edges are simply faster than DTs. Don't cite it.
  - Edges alone: r = 0.41 (n = 29). Interior alone: r = 0.49 (n = 31).
- **The split adds information beyond draft position.** It barely affects where players are drafted (r = 0.21 with
  draft pick).
  - Fit on two draft classes, predict the third, for game get-off: position only 0.57, draft pick 0.69, pick + 10-yd
    split **0.75** (β = 0.36, p = 0.04).
  - For pressure rate, the split adds nothing beyond draft pick out of sample (0.60 vs. 0.59).
- **Mediation: the Combine → threat link runs mostly through game movement.**
  - All DL, 10-yd split → get-off → pressure rate: total 0.40 (0.04 to 0.71), indirect 0.20 (−0.01 to 0.45).
  - **Edges, 10-yd split → get-off → sustained speed → xP rise: total 0.58 (0.29 to 0.82), indirect 0.39 (0.07 to
    0.73), 67% of the total**, mostly through sustained speed (0.25, CI −0.02 to 0.53). The combined path is significant
    with n = 21; the sustained-speed path alone narrowly isn't.
  - **Projecting the score is weak so far.** Edges only (n = 19), held-out draft class, Edge Speed Score: draft pick
    0.31, Combine 0.21, pick + Combine 0.21. The 10-yd split still adds in-sample beyond pick (β = 0.48, p = 0.04).
  - The all-DL indirect path is still borderline.
- **The drills agree with each other** (r = 0.31–0.52 across ~110 DL), so they measure something consistent. It
  just isn't game bend.
- **Even the most game-like drill shows nothing.** Run-and-club turns at about 6.6 yd radius and 3.8 yd/s, close to
  game turns, but a first rough metric shows no link to game traits (|r| < 0.3, n = 29). It would need proper
  segmentation of the drill phases before it's a fair test.
- **The difference is the kind of turn.** Game turns: radius about 7 yd at 4.0 yd/s. Drills: hoop 2.7 yd, body
  control 3.4 yd, pass rush drill 5.2 yd at 4.4 yd/s.
- **One weak lead:** the pass rush drill's minimum arc speed correlates 0.28–0.39 with game traits, but it doesn't
  survive multiple testing.
- **Phrase the null carefully.** Say "shouldn't be read as in-game bend", not "the drills are useless".

---

## Robustness and caveats (for the writeup)

- **Rush types (stunts, inside moves, quick throws):** results are unchanged when restricting to outside-arc rushes
  or adding path-type fixed effects. Turn speed goes from +3.5 to +3.6 to +3.7 pp/SD. Stunts themselves can't be
  reliably identified from the edge's own path, so we don't try to label them.
- **Quick throws** are already excluded by the landmark design (rushes must be alive at T).
- **Play types (chips, stunts, scrambles), `11`.** Film shows single plays are shaped by TE/RB chips, stunts and
  QB movement. Where tracking can see them (a tracked TE or DL partner, about 8% of rushes), they add noise that
  *hides* the effect: on verified one-on-ones, turn speed → pressure is +9.9 pp/SD vs. +3.5 overall. So the headline
  is conservative. **For the writeup, one sentence is enough; don't make it a section.** RB chips and QB movement
  can't be seen and are a limitation.
- **The ghost QB can't follow a QB who leaves the pocket.** It uses pre-snap information only (to avoid leakage), and
  scramble-then-throw plays aren't labeled in the data. This affects xP and STRAIN after the QB moves, not the
  headline result: pressure itself is the NFL's label, computed with the real QB location. Frame xP as "threat to
  the pocket"; flushing the QB is often the rusher winning.
- **We can't see blockers.** A rusher who has beaten his tackle is *able* to turn at speed, so turn speed is partly
  a symptom of winning the rep. Landmarks fix the time order, but not this.
- **Small n at the Combine** (21–30 players). With 176 Combine × game tests run, about 9 would hit p < .05 by
  chance.
- **Weight is a confound.** Heavier players have lower bend, turn speed and get-off (r ≈ −0.35). The 10-yd →
  bend result holds after adjusting for weight (0.61).
- **Use regular season only** (preseason is 19% of rush snaps). Data quirks are in `notes/data_facts.md`.

---

## Figures

| Figure | Shows |
|---|---|
| fig01 | Where pressures happen, and ghost-QB depth over time |
| fig04 | One Will Anderson rush with xP and the ghost QB, frame by frame |
| fig05 | xP calibration and model checks |
| fig07 | Turn radius vs. speed: games vs. drills |
| fig08 | Combine → game scorecard |
| fig10 | Edge Speed Score leaderboard, 200+ rushes: get-off and sustained speed (adjusted for down and distance), xP rise, pressure rate |
| fig13 | Film comparison, same snap (Rams vs. Cardinals, 2024 Wk 17, Q2 1:56): Verse keeps speed through the arc and gets pressure; Young is chipped and stalls |
| fig14 | Correlation grid across players: Combine & draft → game movement → xP rise, STRAIN, pressure |
| fig15 | Edge Speed Score vs. xP rise (players): faster movers threaten the pocket faster, r = 0.69 |

## Open items

- **Weight controls** in the player and Combine models.
- **Pre-register the pass-rush-drill arc-speed metric** before testing it again.
- **Possible extras from `Plans/plan.md`:** a projected score for draft prospects, and hero visuals.
