# Feasibility report: hoop bend → game bend → pressure

NFL Big Data Bowl 2027. Before building anything, we checked whether our outline (`big data bowl.pdf`) can be
measured with this data: are there enough players and snaps, and are the measurements stable? No models were fitted
and no hypotheses were tested.

- **Item-by-item verdicts on the outline:** [`outline_mapping.md`](outline_mapping.md)
- **Every table behind this report:** [`report_full.md`](report_full.md) (same section numbers)
- **Code:** `feasibility/scripts/`. Run `00_cache.py`, then `01`–`08` and `10`–`13`, then `09_build_report.py`.

---

## Bottom line

1. **There are enough players, but only just.** Using regular-season, EDGE-aligned rush snaps, 31 DE/OLB have hoop
   tracking and 100+ rush snaps. Only 25 also have 50+ snaps that contain a measurable turn.
2. **The hoop is the weak link.** It is a noisy test. Hoop bend has a reliability of about 0.5–0.6 (explained below),
   players differ from each other by only about 6%, and most players ran it once.
3. **Game metrics are in better shape.** Get-off is very stable (reliability 0.97). Game bend is reasonably stable
   (0.78), but a turn can only be measured on 13–43% of rush snaps, depending on how strictly a "turn" is defined.
4. **Several outline metrics aren't measurable.** These are speed retention, heading change after the apex,
   turn → apex timing, Combine get-off from the 40, and the 3-cone/shuttle comparison (Link C).
5. **Bend has to be computed as speed × turning rate, not v²/R.** v²/R overstates bend by about 2×, even in the hoop
   where R is known.

---

## What "reliability" means

**Reliability asks: if we measured the same player again, would we get about the same number?**

Think of a bathroom scale. A good scale gives you 180, 180, 181. A bad one gives 175, 186, 179. Both average about
right, but you can't trust the bad scale to tell two people apart. Reliability puts that on a 0-to-1 scale:

- **1.0:** perfectly consistent. A player's second measurement exactly matches his first.
- **0.0:** pure noise. A player's first number tells you nothing about his second.
- **0.6 or higher** is our rough bar for "usable"; **0.8 or higher** is good.

Strictly, it is the share of the differences we see between players that is real rather than measurement noise.
A reliability of 0.5 means half the spread between players is real and half is noise.

**How we estimated it**

- **Test-retest (hoop):** 10 players ran the hoop twice, so we compared their first and second attempts.
- **Loop vs. loop (hoop):** each hoop attempt has a clockwise and a counter-clockwise loop, so we compared them
  for all 109 players. The loops are different tasks, so this understates reliability (§9.1).
- **Split-half (games):** we split each player's rush snaps into odd and even snaps and compared the two averages.
  A player with 300 snaps gets two 150-snap averages. If those agree across players, the metric is stable.
- **Spearman-Brown** adjusts a split-half number up to the full sample. Averaging more snaps cancels more noise, so
  the full average is more reliable than either half.

**Why it matters for us.** Noise shrinks correlations. If hoop bend truly correlated 0.6 with game bend, the
correlation we would actually see is about

> observed r ≈ true r × √(hoop reliability × game reliability) = 0.6 × √(0.55 × 0.78) ≈ **0.39**

With about 30 players, we'd have only about a coin-flip chance (≈ 57%) of detecting an observed 0.39 as
statistically significant, even though the real relationship is fairly strong. That is why reliability gets as much
attention in this report as sample size.

**Spread is the other half.** A metric can be consistent but still useless if every player scores about the same.
We report the between-player SD as a % of the average, and treat under 10% as "players barely differ".

---

## 1. Data checks

- **All expected columns exist.** One really is misspelled: `visitor_team_win_probility_added`.
- **Tracking is clean 10 Hz** in both the Combine and games. Only 8 irregular gaps in 22M game rows, and no
  duplicate frames.
- **2023–24 Combine positions are rounded** to 0.1 ft; 2025 positions are not. This coincides with a year shift
  in hoop values (§3).

## 2. Combine drill coverage

- **Hoop:** 119 attempts by 109 players, all combine DL (33 DE, 29 OLB, 43 DT, 4 NT). **99 ran it once and 10 ran it
  twice.** Direction isn't in the drill name, but every attempt contains both a clockwise and a counter-clockwise
  turn.
- **No other drill name contains "HOOP" or any other arc word.** (Round 2 found two drills with genuine arcs anyway;
  see §9.2.)
- **3-cone and shuttle tracking are thin:** 160 and 170 players across all positions, but few edge rushers (§6).

## 3. Hoop geometry

![Six hoop attempts](fig3a_hoop_paths.png)

- **The hoop is a figure-8, not a circle.** Players loop the right hoop clockwise, cross over, loop the left hoop
  counter-clockwise, then sprint out. Top speed happens on the exit straight, not in the turns.
- **The course is fixed.** Each loop fits a circle of radius ≈ 1.3 yd (varying 12% across attempts), in the same
  position all three years.
- **Players don't hold that radius.** They run straighter and faster on entry and exit. So s²/R overstates
  lateral acceleration by about 2× (11.4 vs. 6.0 yd/s²) and tracks the true value poorly (r = 0.41).
- **Speed × turning rate (s·dψ/dt) is the right measure.** It matches a positions-only estimate (r = 0.91) and the
  tracking system's own acceleration at the apex (r = 0.94). It also works in games, where R is unknown.
- **2025 hoop values run about 0.3 yd/s² lower**, roughly one between-player SD. Standardize within draft year.

## 4. Game pass-rush snaps

- **`EDGE` is the edge alignment.** 56 of 63 DE/OLB line up there on most of their rush snaps. DTs almost never do.
  The `OLB` *alignment* label is used for off-ball defenders, not edge rushers.
- **`time_to_pressure` is blank when there was no pressure.** Blank means "no pressure", not missing data. Pressure
  happens on about 10% of rush snaps. `time_to_qb_hurry` duplicates it.
- **For DL, `blitzing = True` means "rushed the passer".**
- **Every rush snap has tracking frames and a snap event.** Preseason is about 19% of rush snaps. It's excluded by
  default from round 2 on.

## 5. Opponent visibility

- **Game tracking contains only cohort players**: about 4 per play, with no ball, QB, or non-cohort blockers.
- **A cohort tackle is on the field for 36% of DE/OLB rush snaps**, and lined up directly across on 11%.
- **32 rushers have 25+ directly-across snaps**, enough for a tackle-relative robustness check.

## 6. Key sample table (round 1)

DE/OLB, 2023–25 pooled. Snap counts here include preseason and all alignments unless noted.

| | Players |
|---|---:|
| DE/OLB in cohort | 66 |
| with hoop tracking | 62 |
| with 100+ pass-rush snaps | 48 |
| **hoop & 100+ snaps** | **45** |
| hoop & 100+ snaps, no preseason | 36 |
| hoop & 100+ EDGE-aligned snaps | 39 |
| hoop ×2 & 100+ snaps | 5 |
| 3-cone tracking & 100+ snaps | 20 |

Under round 2's stricter conventions (regular season *and* EDGE-only), this becomes **31** (§9.3). Single draft
classes are too small to analyze alone (2025 has 10), so pool the years.

## 7. Example pass-rush trajectories

![Ten rushes by one edge rusher](fig7_rush_trajectories.png)

- **Plays are normalized** so the offense moves up the page and the line of scrimmage is at 0, using the yardline
  fields because the ball isn't tracked.
- **The normalization checks out.** It puts 94% of rushers on the defense's side at the snap, with only 0.2% more
  than half a yard off.

## 8. Is game bend a stable trait? (round 1, quick check)

- **Whole-rush lateral acceleration is very stable within a player** (split-half r = 0.92, 48 DE/OLB).
- **It's on a different scale from the hoop** (median 2.5 vs. 6.0 yd/s²), because most of a rush is straight-line.
  Round 2 refines this by measuring only the turn (§9.3).

---

## 9. Round 2: can each outline metric be measured reliably?

**Conventions:**
- Lateral acceleration is s·dψ/dt.
- Games are regular season only.
- A rush snap is a DE/OLB on a pass play, aligned at EDGE, not nullified.
- Combine metrics are standardized within draft year.

### 9.1 Hoop features, loop by loop

| Feature (per loop) | Reliability, loop vs. loop (109 players) | Retest r, attempt vs. attempt (10 players) | Player spread | Verdict |
|---|---:|---:|---:|---|
| Lateral accel (90th pct) | 0.48 | 0.62 | 6% | best of the set, still weak |
| Entry speed | 0.49 | −0.32 | 6% | not usable |
| Loop time | 0.40 | 0.38 | 6% | not usable |
| Mean speed | 0.09 | −0.13 | 5% | not usable |
| Speed drop (entry − min) | −0.20 | −0.10 | 18% | not usable |
| Speed drop per 100° | −0.10 | −0.08 | 22% | not usable |

![Hoop features: spread vs. reliability](fig9a_hoop_loop_reliability.png)

- **The two loops are different tasks.** Clockwise is a slow 237° loop (apex ≈ 2.2 yd/s). Counter-clockwise is a
  fast 95° arc into the exit sprint. Loop vs. loop therefore understates reliability.
- **The outline's 3 yd/s speed floor doesn't fit the hoop.** It removes 74% of clockwise-loop frames, including the
  apex, so the hoop uses 2 yd/s.

### 9.2 Other Combine drills

- **Two other DL drills contain real arcs:**
  - `BACK_PEDAL_AND_REACT` (a ~3 yd-radius U-turn at about 4 yd/s; 53 DE/OLB)
  - `SHORT_ZONE_BREAK_FLAT_WHEEL` (20 players, 2025 only)
- **Neither can be checked for reliability**, because nearly everyone ran them once. Plots are in `report_full.md`.
- **Get-off from the 40 is unreliable:** retest r = 0.39–0.53 across distance, speed and peak acceleration in the
  first 0.5 s (42 DE/OLB). Tracking starts after the player is already moving.

### 9.3 Game metrics

Each snap runs from the snap until the earliest of: pressure, pass, sack, or 2.5 s. A **turn** is the first stretch
past the line of scrimmage where the rusher's heading rotates toward the pocket at speed (≥ 3 yd/s for ≥ 0.3 s).
The table shows a strict turn-rate threshold (45°/s) and a loose one (20°/s).

| Metric | Snaps where computable (strict / loose) | Reliability (strict / loose) | Verdict |
|---|---:|---:|---|
| Get-off: `player_get_off` | 88% | 0.97 | ✅ solid |
| Get-off: distance at 0.5 s | 100% | 0.97 | ✅ solid |
| Get-off: speed at 0.5 s | 100% | 0.97 | ✅ solid |
| **Bend** (90th pct lateral accel in the turn) | 13% / **43%** | 0.78 / **0.78** | ✅ use the loose turn |
| Snap → turn start | 13% / 43% | 0.49 / 0.84 | ✅ loose only |
| Turn start → apex | 13% / 43% | 0.47 / 0.58 | ❌ |
| Speed drop, turn start → apex | 13% / 43% | 0.30 / 0.46 | ❌ |
| Speed drop per 100° | 10% / 24% | −0.39 / 0.74 | ❌ unstable |
| Heading change after apex | 5% / 22% | 0.08 / −0.39 | ❌ |
| Body orientation − heading after apex | 5% / 22% | 0.87 / 0.85 | ⚠️ rare; meaning unverified |

- **Turns are gradual.** A typical rush rotates toward the pocket at about 15°/s, so a 45°/s threshold only catches
  sharp corners.
- **The 2.5 s cap ends 61% of windows**, while pressure arrives at a median 2.8 s. Late turns are lost.
- **"Toward the pocket" is inferred** as toward the middle of the field. Where a cohort center shows the true ball
  position, this rule is right 99.3% of the time.
- **Orientation (`o`) has a per-player offset.** Every player has a fixed o − heading gap even when running straight
  (−9° to +20°). It may be sensor placement. Correcting for it doesn't change the reliability.

**Players available (regular season, EDGE):**

| | Strict turn | Loose turn |
|---|---:|---:|
| DE/OLB with 100+ rush snaps | 33 | 33 |
| …with hoop tracking | 31 | 31 |
| Hoop & 50+ turn snaps | 12 | 25 |
| Hoop & 100+ turn snaps | 7 | 18 |

### 9.4 Other outline inputs

For the 31 players with hoop tracking and 100+ rush snaps:
- **Weight, arm length, wingspan and hand size** exist for all 31.
- **`ten_yd_split`** exists for 21.
- **Official 3-cone and shuttle times** exist for only **6** (both) and 8 (3-cone alone).

There is no field-surface information anywhere in the data.

### 9.5 What this means for the project

- **Link B (hoop bend → game bend) is possible but underpowered.**
  - With 25–31 players, hoop reliability about 0.55 and game bend 0.78, only a true correlation of about 0.75 or
    higher would be reliably detected.
  - Lead with the reliability finding, which the outline already lists as its fallback.
- **Link A (game bend → pressure) has the data it needs:** 15,846 rush snaps, about 6,800 with a measurable turn.
  Snaps without pressure must be treated as censored.
- **Link C (hoop vs. stopwatch drills) is not feasible.** Only 6 players have both times.
- **The full list of outline changes** is at the end of [`outline_mapping.md`](outline_mapping.md).
