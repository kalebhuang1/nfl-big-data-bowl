# Project notes: edge rushers, get-off and sustained speed, and the Combine

The running record of what we've built and found, and the numbers we'll need for the writeup. Every feature is defined
in `eda/fig/feature_definitions.md`. Full tables are in `eda/out/`, figures in `eda/fig/`, and code in `eda/01`–`11`
(run in order after `pipeline/build_cache.py`).

**Sample:** regular-season pass rushes by DE/OLB lined up at `EDGE`, 2023–25. That's 13,966 rushes from 56 players;
12.1% end in pressure. Player-level results use the 30 players with 100+ rushes.

---

## The story

1. **Edge rushers get pressure through a quick get-off and keeping their speed after the snap.** Get-off (speed at
   0.5 s) and sustained speed (0.5–2.0 s, every rush), both adjusted for down and distance, form the **Edge Speed
   Score**. It correlates 0.56 with pressure rate across players.
2. **The Combine's 10-yd split carries into games.** It correlates 0.50 with game get-off, 0.55 with sustained speed and
   0.60 with the Edge Speed Score (21 edge rushers).
3. **The Combine's bend drills don't** (r between −0.07 and 0.13 with every game measure, 30 players).
4. **Why the drills miss:** they test tight, slow turns. Game turns are wide arcs taken at speed. So bend-drill scores
   shouldn't be read as in-game bend.

Pressure rate (the NFL's label) is the headline outcome. Expected pressure (xP) is our own model, so it's supporting
evidence and the tool for showing single plays.

---

## What we built

| Piece | What it is | Script |
|---|---|---|
| **Edge Speed Score** | Equal-weight get-off + sustained speed, both adjusted for down and distance, shrunk slightly toward the group mean, scaled to 50 ± 10. | `08` |
| **Down-and-distance adjustment** | Regression of speed on 12 situations with a separate intercept per player; each rush's situation effect is subtracted. | `common.rush_speed_adj` |
| **Landmark design** | Rush-level tests measure features only up to T (2.0 s), on rushes still alive at T, and predict pressure *after* T. Models use player fixed effects plus down, distance and play action, with SEs clustered by player. | `02` |
| **Ghost QB** | Predicted QB location from pre-snap information only, with seasons held out. | `04` |
| **xP** | LightGBM probability of pressure in the next 1.0 s, built on the ghost QB. Scored on held-out seasons. | `04` |
| **STRAIN** | Published benchmark (Nguyen, Yurko & Matthews 2023), computed against the ghost QB. | `05` |
| **Combine link** | 10-yd split → game movement → pressure, with bootstrap CIs. | `06`, `10` |

---

## Key numbers

### Rush by rush (rushes alive at 2.0 s, within-player, pressure after 2.0 s)

| Feature in the first 2.0 s | pp of pressure per SD | 95% CI | Rushes |
|---|---:|---|---:|
| **Sustained speed, every rush** | **+5.3** | +4.4 to +6.2 | 11,211 |
| Sustained speed, rushes with no turn | +3.8 | +2.8 to +4.8 | 6,150 |
| Get-off (speed at 0.5 s), every rush | +2.5 | +1.9 to +3.0 | 11,213 |
| Turn speed, rushes with a turn only | +3.5 | +2.4 to +4.6 | 5,061 |
| Turn tightness (curvature) | −0.6 | p = 0.29 | 5,061 |

### Edge Speed Score (30 players)

| | |
|---|---:|
| r with pressure rate | 0.56 |
| Built from half his rushes → pressure rate on the other half | 0.55 |
| Split-half reliability | 0.96 |
| Among the 19 players with 200+ rushes: r with pressure rate | 0.67 |
| r with xP rise (supporting) | 0.69 |

- **It's a speed ranking, not a best-pass-rusher ranking.** Nic Scourton is 8th in speed and 20th in pressure; Lukas Van
  Ness is 6th and 16th (of 30).
- **Don't claim it forecasts future pressure better than past pressure does.** It ties: first half → second half 0.33
  vs. 0.34; season → next season 0.41 vs. 0.39.
- **Leaderboard (fig10) shows 200+ rushes only (19 players).** Top 5: Chop Robinson, Will Anderson, YaYa Diaby, Jared
  Verse, Lukas Van Ness. Below 200 rushes a rank can hinge on a game or two: Jack Sawyer (127 rushes) ranks 2nd of 30,
  but 40% of his rushes came in two games, and resampling by game puts him anywhere from 1st to 16th.
- **Why sustained speed, not turn speed.** Turn speed only exists on rushes where the rusher reached the corner (36% of
  rushes), which are mostly reps he was already winning. Before the down-and-distance adjustment, the sustained-speed
  score matched or beat the turn-speed score on every check, and rankings barely changed (ρ = 0.95).
- **Down and distance.** Usage varies (3rd-and-7+ is 3% to 37% of a player's rushes), and rushers are faster on passing
  downs: relative to 1st & 7–10, +0.33 yd/s get-off and +0.52 sustained on 3rd & 7–10, but +0.20 and +0.27 on 3rd & 1–3.
  Adjusting lowers r with pressure rate from 0.63 to 0.56; r with the unadjusted score is 0.98.
- **Play action is not adjusted for.** It's a larger effect (−0.47 get-off, −0.78 sustained), but controlling for it
  weakens the link to pressure (0.51).
- **Equal weights:** out-of-sample r with pressure rate is 0.55, vs. 0.50 for get-off alone and 0.47 for sustained
  speed alone.

### Combine → games (edge rushers)

| | n | r |
|---|---:|---:|
| **10-yd split → game get-off** | 21 | **0.50** |
| **10-yd split → sustained speed** | 21 | **0.55** |
| **10-yd split → Edge Speed Score** | 21 | **0.60** |
| 10-yd split → pressure rate | 21 | 0.42 |
| Bend drills → game bend | 30 | −0.07 |
| Bend drills → game get-off | 30 | 0.01 |
| Bend drills → sustained speed | 30 | 0.13 |
| Bend drills → Edge Speed Score | 30 | 0.08 |
| Bend drills → pressure rate | 30 | −0.02 |

- **Does the split reach pressure through game movement?** Path: 10-yd split → get-off → sustained speed → outcome,
  controlling for weight, n = 21.
  - Ending in pressure rate: total 0.42 (0.08 to 0.73), through game movement 0.30 (−0.06 to 0.75), 70% of the total.
    The size fits the story, but the interval crosses zero.
  - Ending in xP rise: total 0.58 (0.29 to 0.82), through game movement 0.39 (0.07 to 0.72), 67%.
- **Beyond draft position:** with draft pick in the model, the split still predicts the Edge Speed Score (β = 0.48,
  p = 0.04, n = 19). Predicting the score for a held-out draft class is weak (draft pick 0.31, Combine 0.21), so
  don't present a prospect projection.
  We don't pool the positions.
- **Individual bend drills:** none of the hoop, pass rush or body control scores relates significantly to xP rise,
  the Edge Speed Score or sustained speed. Across 55 drill × game tests, 3 reached p < .05, about what chance gives.
- **Speed in the drills is a weak hint at most:** average speed while turning in the drills correlates 0.25–0.35 with
  the game measures, not significant.
- **The 40-yard dash tracking adds nothing beyond the official split.** The first 1–3 yd of the dash are unreliable
  (a player's two attempts agree only 0.32–0.44, vs. 0.92 at 10 yd). Game get-off (split-half 0.95) and the 10-yd
  region of the dash are both stable, so noise is not what holds the link near 0.5; a dash has no snap and no blocker.
  This check was run once and is not in a script.
- **The drills agree with each other** (r = 0.31–0.52 across ~110 DL), so they measure something consistent. It just
  isn't game bend.
- **The difference is the kind of turn.** Game turns: radius about 7 yd at 4.0 yd/s. Drills: hoop 2.7 yd, body
  control 3.4 yd, pass rush drill 5.2 yd at 4.4 yd/s (fig07).
- **Phrase the null carefully.** Say "shouldn't be read as in-game bend", not "the drills are useless".

### xP and the ghost QB (supporting)

| Model | AUC (held-out seasons) |
|---|---:|
| Fixed QB spot | 0.837 |
| Ghost QB | 0.843 |
| **Ghost QB + STRAIN features (official)** | **0.846** |
| STRAIN alone, smoothed | 0.68 |

- **Player measures use only the first 3.0 s of a rush.** AUC is 0.86 up to 3 s and 0.72 after, because the real QB has
  often left the ghost QB's spot.
- **xP tops out around 0.2–0.3 at the moment of pressure.** It's calibrated; the cap comes from not seeing the QB or
  the blockers.
- **xP rise and peak xP are the same thing at the player level** (r = 0.98–1.00).

| Metric | Repeatability | r with pressure rate | First half → second half | Season → next season |
|---|---:|---:|---:|---:|
| Past pressure rate | 0.77 | – | 0.34 | 0.39 |
| STRAIN | 0.94 | 0.72 | 0.48 | 0.58 |
| xP rise | 0.96 | 0.63 | 0.32 | 0.75 |
| Edge Speed Score | 0.95 | 0.56 | 0.33 | 0.41 |

The halves test has 30 players; the seasons test has 28 season pairs from 18 players.

---

## Caveats for the writeup

- **Small samples at the Combine:** 21 edge rushers have a 10-yd split and 30 have drill tracking.
- **We can't see blockers.** A rusher who has beaten his tackle can keep his speed, so sustained speed is partly a
  sign of winning the rep.
- **Chips and stunts** (`11`): visible on about 8% of rushes, where they add noise that hides the speed effect. One
  sentence in the writeup is enough.
- **The ghost QB can't follow a QB who leaves the pocket.** This affects xP, not pressure rate. Jordan Burch is the
  clearest case: his xP spikes come disproportionately on play action and heavy sets, and convert to pressure half as
  often as other edges'. His film is still to be checked.
- **Weight:** heavier players are slower at get-off and sustained speed (r ≈ −0.3).
- **Regular season only.** Data quirks are in `notes/data_facts.md`.

---

## Figures

| Figure | Shows |
|---|---|
| fig01 | Where pressures happen, and ghost-QB depth over time |
| fig04 | One Will Anderson rush with xP and the ghost QB, frame by frame |
| fig05 | xP calibration and model checks |
| fig07 | Turn radius vs. speed: games vs. drills |
| fig08 | Combine → game scorecard: 10-yd split vs. bend drills |
| fig10 | Edge Speed Score leaderboard, 200+ rushes |
| fig13 | Film comparison, same snap (Rams vs. Cardinals, 2024 Wk 17, Q2 1:56): Verse keeps his speed and gets pressure; Young is chipped and stalls |
| fig14 | Correlation grid: Combine & draft → game movement → pressure |
| fig15 | Edge Speed Score vs. pressure rate (players), r = 0.56 |

## Open items

- Check Jordan Burch's film.
- Renumber the figures in paper order once the final set is chosen.
