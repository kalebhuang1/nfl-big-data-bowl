# Outline vs. data: what we can actually measure

This document goes through our project outline (`big data bowl.pdf`) item by item and says whether the data supports it.
Evidence comes from `feasibility/report.md`, cited as §section; the full tables are in `feasibility/report_full.md`
under the same section numbers. You don't need to read the report first. Each item
gives the key numbers and what they mean.

**Scope:** both feasibility rounds checked only *measurability*: do enough players and snaps exist, and does a player
look the same when measured twice? We have not tested whether hoop bend predicts game bend, or whether anything
predicts pressure. Those are the analyses themselves.

**Status key**
- **Feasible:** works as written.
- **Feasible with changes:** works if we change the definition, threshold or sample.
- **Not feasible:** the data can't support it.
- **Not yet checked:** outside what we've tested so far.

**Two terms used throughout**
- **Reliability** (0 to 1) is how consistent a player's value is from one measurement to the next. For the hoop,
  compare one attempt or loop with another; for games, odd-numbered snaps against even ones. We treat **0.6+** as
  usable.
- **Spread** is how much players differ from each other, as a % of the average. Under **10%** means players look
  nearly identical, so a metric can't rank them.

---

## At a glance

| Outline item | Status |
|---|---|
| Revealed bend / implied lean angle | Feasible with changes |
| Hoop as a "fixed-radius, cleaner" bend test | Feasible with changes (the "cleaner" claim does not hold) |
| Player scope: DE/OLB, add DT if < 25 | Feasible |
| Get-off, Combine (40 first 0.5 s) | Not feasible (unreliable) |
| Get-off, Combine (DL drill starts) | Not yet checked |
| Get-off, game | Feasible |
| Bend, Combine (s² / fitted R) | Feasible with changes (use s·dψ/dt; reliability is weak) |
| Bend, game (turn window) | Feasible with changes (loosen the turn definition) |
| Speed retention, Combine | Not feasible |
| Speed retention, game | Not feasible (unreliable) |
| Flatten, heading change after apex | Not feasible (unreliable) |
| Flatten, o − dir gap | Feasible with changes (low coverage, unverified meaning) |
| Phase timing: snap → turn | Feasible with changes (loose turn definition only) |
| Phase timing: turn → apex | Not feasible (unreliable) |
| Phase timing: apex → pressure | Not yet checked |
| Processing: smoothing, 90th percentile | Feasible |
| Processing: 3 yd/s speed floor | Feasible in games; Not feasible for the hoop |
| Processing: per-attempt hoop circle fit | Feasible with changes (describe only; don't use for bend) |
| Processing: normalize plays, LOS at x = 0 | Feasible |
| Processing: turn window toward the pocket | Feasible with changes |
| Link A: game bend → pressure (survival model) | Not yet checked (data is in place, with caveats) |
| Link A: get-off × bend interaction | Not yet checked (data is in place) |
| Link B: hoop bend → game bend | Feasible with changes (n ≈ 25–31; underpowered) |
| Link B: empirical Bayes, disattenuation | Feasible with changes |
| Link C: hoop vs. 3-cone / shuttle times | Not feasible (6 players) |
| Rusher categories (2×2) | Feasible with changes |
| Exploratory: arm length / wingspan | Feasible (inputs only; relationship not checked) |
| Exploratory: left vs. right turns | Feasible with changes |
| Exploratory: mass-adjusted force | Feasible |
| Reliability: hoop test-retest ICC | Feasible with changes (10 players) |
| Reliability: odd/even split-half | Feasible |
| Reliability: "how many reps or snaps until stable" | Feasible for snaps; Not feasible for hoop reps |
| Viz: animated rush comparison | Feasible |
| Viz: hoop vs. game scatter + 3-cone vs. game | Feasible with changes (drop the 3-cone panel) |
| Viz: phase timing bars | Feasible with changes |
| Viz: rusher profile cards | Feasible |
| Limitation: deceleration-spike flag | Not yet checked |
| Limitation: ground friction | Not feasible |
| Stretch: frame-level expected pressure | Not feasible |
| Stretch: counter-move capacity | Not yet checked (likely too thin) |
| Stretch: tackle-relative subsample | Feasible |

---

## 1. Core idea

### Revealed bend: implied lean tan(θ) = v² / (g·R) = a_c / g
- **Status:** Feasible with changes.
- **Evidence:**
  - Computing a_c as v²/R gives the wrong answer even in the hoop, where R is known (§3). Players don't hold a
    constant radius: they are fastest on the straighter entry and exit, so v²/R comes out about **2× too high**
    (11.4 vs 6.0 yd/s²).
  - It also tracks true lateral acceleration poorly (attempt-level r = 0.41).
  - Measuring a_c directly as speed × turning rate (s·dψ/dt) agrees with a positions-only estimate
    (r = 0.91, ratio 1.00) and with the tracking system's own acceleration column at the apex (r = 0.94).
- **Change:** define a_c = s·dψ/dt and keep tan(θ) = a_c / g, with g = 10.73 yd/s².
  - Typical values: hoop ≈ 6.0 yd/s² → θ ≈ 29°; game turns ≈ 3.1–4.4 yd/s² → θ ≈ 16–22° (§3, §9.3).
  - θ is a one-to-one transform of a_c. It's good for presentation but adds no information.

### Key innovation 1: the hoop as a fixed-radius bend test, "much cleaner than any game rep"
- **Status:** Feasible with changes. The "cleaner" claim is not supported.
- **Evidence:**
  - The hoop *is* a fixed course. It's a figure-8 around two hoops, fitted radius ≈ 1.3 yd (varies 12% across
    attempts), in the same position all three years (§3).
  - **It is not a cleaner measurement than game reps.**
    - The best hoop feature has reliability of about 0.5–0.6: 0.48 comparing the two loops, and 0.62 attempt to
      attempt, but only 10 players ran it twice (§9.1).
    - Players differ by only 6%.
    - Game bend reaches 0.78 (§9.3).
  - The hoop is also a different physical regime from game rushes: a tight 1.3 yd radius at 2–4 yd/s (§3, §9.1).
- **Change:** describe the hoop as "a standardized, but noisy, single-attempt bend test" and drop "much cleaner".

### Key innovation 2: phases measured in both Combine and games
- **Status:** Feasible with changes.
- **Evidence:** in games, get-off, bend and snap→turn timing are measurable. On the Combine side, only bend comes from
  the hoop, and it is weak. Combine get-off and speed retention are unreliable (§9.1, §9.2).
- **Change:** claim phase breakdowns for games, and Combine-to-game comparisons only for bend.

---

## 2. Data and scope

### Players: DE/OLB, expand to DT if fewer than ~25 have hoop + 100+ rush snaps
- **Status:** Feasible.
- **Evidence:**
  - With the agreed conventions (regular season, EDGE-aligned, not nullified), **33 DE/OLB have 100+ rush snaps and
    31 of them have hoop tracking** (§9.3).
  - That is fewer than round 1's 45, which included preseason and all alignments (§6). Preseason is about 19% of
    snaps (§4).
- **Change:** none needed for the trigger. Note that the *effective* sample for game bend is smaller; see Link B.

### Combine: hoop (primary bend measure)
- **Status:** Feasible with changes.
- **Evidence:**
  - 109 players ran it, 62 of them DE/OLB.
  - 99 of the 109 ran it once (§2).
  - 2025 values run about 1 SD lower than 2023–24, which coincides with a change in how positions are recorded (§3).
- **Change:** standardize within draft year (now our convention) and use the clockwise loop (§9.1).

### Combine: first 0.5 s of the 40 and DL drill starts (get-off)
- **Status:** 40 = Not feasible. DL drill starts = Not yet checked.
- **Evidence:**
  - 52 DE/OLB have a tracked 40, and 46 ran it twice.
  - Tracking begins after the player is already moving, so the start had to be re-anchored.
  - Attempt-to-attempt reliability is 0.39–0.53 across distance, speed and peak acceleration (42 DE/OLB; §9.2).
- **Change:** drop Combine get-off from the main analysis, or note it as unreliable. If we want a Combine get-off,
  the official `ten_yd_split` exists for 53 DE/OLB (§9.4); its reliability can't be checked.

### Combine: 3-cone and shuttle tracking (baseline comparison)
- **Status:** Not feasible as a baseline.
- **Evidence:** of the 31 Link B players, 11 have 3-cone tracking and 7 have shuttle tracking. Only **6** have both
  official stopwatch times (§9.4).
- **Change:** drop Link C (see below), or mention the comparison descriptively for a handful of players.

### Combine: no body orientation
- **Status:** Feasible. The outline's statement is confirmed: there is no `o` column in combine tracking (§9.4).

### Game: only cohort players tracked
- **Status:** Feasible. Confirmed (§5).
- **Evidence:**
  - The median play has about 4 tracked players, with no ball, QB, or non-cohort blockers.
  - We can't see the ball's position, but "inside" (the pocket side) can be inferred as toward the middle of the
    field. On 4,505 snaps where a cohort center reveals the ball, this rule is right **99.3%** of the time (§9.3).

### Game: orientation `o` lets us measure shoulder turn
- **Status:** Feasible with changes.
- **Evidence:**
  - `o` is present, but every player has a **fixed o − dir offset even when running straight at speed**. Player
    medians range from −9° to +20°, and the offset is perfectly repeatable (§9.3).
  - It may be how the sensor sits on the pads; the data can't say. Nothing in the data confirms that `o` means
    "shoulders."
- **Change:** subtract each player's straight-running offset before using `o`, and call it "body orientation," not
  "shoulder turn."

### player_play and combine_results columns
- **Status:** Feasible. Every listed column exists (§1). Things to know:
  - `time_to_pressure` is blank whenever there was **no** pressure. Blank means "no pressure," not "missing" (§4).
  - `time_to_qb_hurry` duplicates it.
  - The column `visitor_team_win_probility_added` really is misspelled.
  - Arm length, wingspan, hand size and weight cover all 66 DE/OLB.
  - `three_cone` covers 24, `short_shuttle` 25 and `ten_yd_split` 53 (§9.4).

---

## 3. Metrics

### Get-off, game: player_get_off, distance and speed at 0.5 s
- **Status:** Feasible.
- **Evidence:** available on 88–100% of rush snaps, with reliability **0.97** for all three (§9.3).
- **Change:** none. This is our most solid game metric.

### Bend, Combine: hoop lateral acceleration (s² / fitted R)
- **Status:** Feasible with changes.
- **Evidence:**
  - s²/R is biased (see Core idea).
  - The best hoop bend feature is the clockwise loop's 90th-percentile lateral acceleration: reliability
    0.48–0.62, players differ by only 6% (§9.1). Both fall short of our usable bars.
- **Change:** use s·dψ/dt on the clockwise loop, with a 2 yd/s speed floor. Report its reliability alongside every
  result that uses it.

### Bend, game: lateral acceleration through the turn window
- **Status:** Feasible with changes.
- **Evidence:**
  - With a strict turn definition (heading rotating inside ≥ 45°/s), only **13% of rush snaps** contain a turn.
    Typical rushes rotate at about 15°/s.
  - With 20°/s, coverage rises to **43%**, and reliability is **0.78** either way (§9.3).
- **Change:** use the 20°/s definition, and show the strict version as a sensitivity check.

### Speed retention: speed lost entry → apex, per degree (Combine and game)
- **Status:** Not feasible.
- **Evidence:**
  - In the hoop, reliability is about zero or negative, whether comparing loops or attempts (§9.1).
  - In games it is 0.30–0.46 for the raw drop. The per-degree version swings from −0.39 to 0.74 depending on the
    turn definition (§9.3).
- **Change:** drop speed retention as a standalone phase. Bend already uses speed through the turn.

### Flatten: heading change after apex, and o − dir gap
- **Status:**
  - Heading change: Not feasible.
  - o − dir: Feasible with changes.
- **Evidence:**
  - Heading change after the apex has reliability ≤ 0.08.
  - The o − dir gap is reliable (0.85 after removing each player's fixed offset), but it can only be computed on
    5–22% of snaps, because it needs 0.5 s of tracking after the apex before the cutoff (§9.3).
- **Change:** keep o − dir as an exploratory "body orientation after the apex" measure with the caveats above. Drop
  heading change.

### Phase timing: snap → turn, turn → apex, apex → pressure
- **Status:**
  - Snap → turn: Feasible with changes.
  - Turn → apex: Not feasible.
  - Apex → pressure: Not yet checked.
- **Evidence:**
  - Snap → turn has reliability 0.84 with the 20°/s turn definition, but only 0.49 with 45°/s.
  - Turn → apex is 0.47–0.58 (§9.3).
  - Apex → pressure involves the outcome, so it was out of scope. It can only exist on snaps where pressure arrives
    after a detectable apex; pressure follows on about 10% of rush snaps (§4).
- **Change:** keep snap → turn. Drop turn → apex. Check apex → pressure once outcome work starts.

### Processing rules
- **Smoothing (Savitzky-Golay) and 90th percentile instead of max:** Feasible. We use both throughout.
- **3 yd/s speed floor:**
  - Games: Feasible.
  - Hoop: Not feasible. In the clockwise loop, 74% of frames, including the apex, are below 3 yd/s (median minimum
    speed 2.24 yd/s; §9.1).
  - **Change:** use 2 yd/s in the hoop and 3 yd/s in games.
- **Per-attempt least-squares hoop circle:** Feasible with changes.
  - One circle over the whole attempt fits badly, because the drill is a figure-8. Per-loop circles fit well
    (radius ≈ 1.3 yd), but players don't follow them (§3).
  - **Change:** keep the circle only to describe the course. Don't use R in the bend calculation.
- **Normalize plays (offense same direction, LOS at x = 0):** Feasible. The line of scrimmage, computed from the
  yardline fields, puts 94% of rushers on the defense's side at the snap, with only 0.2% more than half a yard off
  (§7).
- **Turn window ("past the LOS, heading rotates from upfield toward the pocket"):** Feasible with changes.
  - "Toward the pocket" uses the middle-of-field rule (99.3% correct).
  - Results depend heavily on the turn-rate threshold: coverage runs from 15% to 47% at the 3 yd/s floor (§9.3).
  - **Change:** write the exact definition into the outline: first ≥ 0.3 s run past the LOS, rotating inside at
    ≥ 20°/s with s ≥ 3 yd/s, starting within 60° of straight upfield.
  - The window ends at the earliest of pressure, pass, sack, or 2.5 s. About 61% of windows reach the 2.5 s cap, and
    pressure arrives at a median 2.8 s (§4, §9.3), so late turns are cut off.

---

## 4. Methodology

### Step 0: feasibility check
- **Status:** Done (§6, §9.3, this document).

### Link A: game bend → time to pressure (survival model, player random effects)
- **Status:** Not yet checked. That is the analysis itself; the data for it is in place.
- **Evidence:**
  - There are 15,846 regular-season EDGE rush snaps from 56 DE/OLB. About 6,800 (43%) have a measurable turn
    (§9.3).
  - Pressure is only timestamped when it happens (about 10% of rush snaps; §4). Snaps without pressure must be
    treated as censored at the end of the rush.
- **Change:**
  - Define the censoring time explicitly, for example the pass-forward or sack time.
  - Bend must be measured *before* pressure (the window already stops at `time_to_pressure`).
  - Expect selection: snaps with a measurable turn are not a random subset.

### Link A: get-off × bend interaction
- **Status:** Not yet checked. Both inputs are measurable on the same snaps: get-off on nearly all, bend on 43%.

### Link B: hoop bend → game bend (player level)
- **Status:** Feasible with changes. It is underpowered.
- **Evidence:**
  - 31 DE/OLB have hoop tracking and 100+ rush snaps; 25 have hoop tracking and 50+ turn snaps (§9.3, §9.4).
  - With hoop reliability around 0.55 and game bend 0.78, an observed correlation is about 0.65 × the true one.
  - At n = 31, we can reliably detect an observed r ≈ 0.49, which means a **true r ≈ 0.74**. At n = 25 it's
    ≈ 0.82.
  - "Same physical quantity" is true in units, but the hoop (tight radius, 2–4 yd/s) and games (wider, faster)
    are different regimes (§3).
- **Change:** present Link B as a reliability-limited test and lead with the reliability finding. Drop the "cleanest
  test" framing.

### Link B: empirical Bayes shrinkage, disattenuated correlation
- **Status:** Feasible with changes.
- **Evidence:** players' turn-snap counts vary widely (median 131 among the 33 with 100+ rush snaps), so shrinkage
  is appropriate. But the hoop reliability used for disattenuation rests on **10 retest players**: round 1's
  confidence interval for the retest r ran from 0.20 to 0.93 (§3).
- **Change:** report disattenuated estimates with an interval that reflects the uncertain hoop reliability, or use the
  loop-based estimate (0.48) as a conservative bound.

### Link C: does hoop bend add beyond 3-cone and shuttle times?
- **Status:** Not feasible.
- **Evidence:** only **6** of the 31 Link B players have both official times; 8 have the 3-cone alone (§9.4).
- **Change:** drop it, or turn it into a one-paragraph descriptive note.

### Rusher categories (high/low hoop × high/low game)
- **Status:** Feasible with changes.
- **Evidence:** with hoop reliability around 0.5, many players near the middle would land in a different quadrant on
  a re-test (§9.1).
- **Change:** use shrunken estimates, show uncertainty bars, and label only players clearly away from the cut lines.

### Exploratory: arm length / wingspan vs. bend
- **Status:** Feasible for the inputs; the relationship has not been checked.
- **Evidence:** arm length and wingspan exist for all 66 DE/OLB (§9.4).
- **Change:** **Mike Green is not in the data** (no player by that name among the 510). Pick an example from the
  cohort.

### Exploratory: left vs. right side turns
- **Status:** Feasible with changes.
- **Evidence:**
  - In games, the rusher's side is known from the middle-of-field rule (99.3%; §9.3).
  - In the hoop, the clockwise and counter-clockwise loops are *different tasks*: a 237° slow loop vs. a 95° fast
    arc (§9.1). They can't be compared as left vs. right.
- **Change:** do left vs. right in games only.

### Exploratory: mass-adjusted force (lateral accel × weight)
- **Status:** Feasible. `combine_weight` covers all 66 DE/OLB (§9.4). It's a rescaling of bend, so its reliability
  equals bend's.

---

## 5. Reliability

- **Hoop test-retest ICC:** Feasible with changes. Only 10 players ran the hoop twice, 5 of them in the Link B pool
  (§2, §6).
  - **Change:** supplement it with the clockwise-vs-counter-clockwise comparison, but say it understates reliability
    because the loops differ (§9.1).
- **Odd/even split-half for rush snaps:** Feasible (§8, §9.3).
- **"How many hoop reps or rush snaps until bend is stable":**
  - Rush snaps: Feasible. The split-half results let us project this.
  - Hoop reps: Not feasible. No player ran the hoop more than twice.

---

## 6. Visualizations and deliverables

- **Animated rush comparison, high- vs. low-bend rushers:** Feasible. Tracking supports it, and an example static
  version is in §7. Only cohort players can be shown, so blockers and the QB are usually missing.
- **Hoop vs. game bend scatter, with 3-cone vs. game bend:** Feasible with changes. The hoop panel has about 25–31
  points. The 3-cone panel would have about 8 with official times, or 11 with tracking.
  - **Change:** drop the 3-cone panel, or note how few points it has.
- **Phase timing bars per rusher:** Feasible with changes. Only snap → turn is reliable; turn → apex is not (§9.3).
  - **Change:** use get-off, snap → turn and bend as the phases.
- **One-page rusher profile cards:** Feasible. Include only metrics with reliability of at least 0.6.

---

## 7. Limitations

- **No height or joint data:** confirmed. Implied lean is a lower bound.
- **No blocker, QB or ball tracking:** confirmed (§5).
  - The plan to flag snaps with sudden deceleration spikes as contact: Not yet checked.
  - A cohort tackle is on the field for 36% of DE/OLB rush snaps (§5, round 1 definitions), so contact can be seen
    directly on some snaps.
- **Only players who earned snaps:** confirmed. Of 66 DE/OLB, 33 have 100+ regular-season EDGE rush snaps (§9.3).
- **Small sample per position group:** confirmed.
- **Ground friction "can only be estimated":** Not feasible. There is no surface or stadium field in the data (§9.4).
  - **Change:** move to "not addressed", unless we bring in external surface data.

---

## 8. Stretch goals

- **Frame-level expected pressure model:** Not feasible as usually built. It needs QB, ball and blocker positions,
  which aren't tracked (§5).
- **Counter-move capacity (shuttle deceleration vs. inside-move frequency):** Not yet checked, but thin. Only 7 Link B
  players have shuttle tracking (§9.4).
- **Tackle-relative subsample:** Feasible as a robustness check.
  - 36% of DE/OLB rush snaps have a cohort tackle on the field, and 11% have one lined up directly across.
  - 32 rushers have 25+ directly-across snaps (§5).
  - These were counted with round 1 definitions, which included preseason; rerun them under the new conventions.

---

## Outline edits to make before starting analysis

1. **Redefine bend as s·dψ/dt everywhere.** Remove s²/fitted R, and keep the circle fit only to describe the course.
2. **Use separate speed floors:** 2 yd/s for the hoop (the apex is slower than 3 yd/s) and 3 yd/s for games.
3. **Use only the hoop's clockwise loop**, standardized within draft year. State its reliability (about 0.5–0.6)
   and the 6% between-player spread next to every hoop result.
4. **Drop "much cleaner than any game rep."** Game bend is more reliable than hoop bend (0.78 vs. about 0.5–0.6).
5. **Write down the game turn window precisely:** inside rotation ≥ 20°/s at s ≥ 3 yd/s for ≥ 0.3 s, past the LOS,
   starting from a mostly-upfield heading, with "inside" = toward the middle of the field. Keep 45°/s as a
   sensitivity check.
6. **Cut phases that aren't measurable:** speed retention (Combine and game), heading change after the apex,
   turn → apex timing, and Combine get-off from the 40.
7. **Keep game get-off, game bend and snap → turn timing** as the phase set. Rename o − dir to "body orientation"
   and correct each player's fixed offset.
8. **Drop Link C** (6 players with both stopwatch times) and the 3-cone panel of the scatter plot.
9. **Reframe Link B as reliability-limited.**
   - n ≈ 25–31; only a true correlation of about 0.75 or more would be reliably detected.
   - Lead with the reliability finding, which the outline already lists as the fallback.
10. **Specify Link A's censoring** (no pressure = censored at the pass or sack time). Note that bend is measured only
    on the 43% of snaps with a turn.
11. **Do left vs. right turns in games only.** The two hoop loops aren't mirror images.
12. **Replace the Mike Green example** with a cohort player, move ground friction to "not addressed", and drop the
    frame-level expected-pressure stretch goal.
