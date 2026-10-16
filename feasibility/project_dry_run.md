# Project dry run: will anything derail us?

We walked through the whole outline (`big data bowl.pdf`) in the order we'd build it, checking each step against
the real data for anything that would stop the project. These were quick one-off checks on the cached data. No
models were fitted and no results are claimed. Section numbers (§) refer to `feasibility/report.md`.

---

## Verdict

**No hard blocker.** Every core piece can be built with this data and our tools. Three things would hurt us if we
built the outline as written, and each has a known fix:

| Risk | Why it matters | Fix |
|---|---|---|
| 🔴 **Link A is partly circular** | Getting to the QB *requires* turning toward him. A turn is detected on 64% of pressure snaps but only 40% of non-pressure snaps, so "bend on this snap" partly *is* the pressure. A naive model would find a strong effect no matter what. | Landmark design: measure bend only up to a fixed early time (2.0 s), then model pressure *after* that time. Enough data survives (below). |
| 🟠 **Link B is underpowered** | 25–31 players, hoop reliability about 0.55, game bend 0.78. Only a true correlation of about 0.75 or more would be reliably detected. | Present Link B as a reliability-limited test, which the outline already lists as its fallback. Make the game-side story the centerpiece. |
| 🟠 **"Bend" in games is gentle curvature, not corner-turning** | The median detected turn is only 19°. Real corner bends (≥ 45°) happen on about 5% of rush snaps, around 24 per player. | Call it "rush-path bend" or "arc tightness", not "turning the corner". Use the rare true corners for illustrations only. |

Several outline pieces should be **cut** because the data can't support them: Link C, speed retention,
heading-change "flatten", turn → apex timing, Combine get-off from the 40, the deceleration-spike contact flag, ground
friction, and the frame-level expected-pressure model. Details are below.

---

## Step-by-step

🟢 = works as planned · 🟡 = works with a change · 🟠 = works but weak · 🔴 = must redesign · ⚫ = cut

| # | Outline step | Status | One-line reason |
|---|---|:-:|---|
| 0 | Data loading and environment | 🟢 | Clean 10 Hz data; R and Python can run every planned model |
| 1 | Hoop bend pipeline | 🟠 | Builds fine; measurement is noisy (reliability about 0.5–0.6, 6% spread) |
| 2 | Game play normalization | 🟢 | LOS check passes; pocket side 99.3% correct |
| 3 | Game turn window and bend | 🟡 | Use a 20°/s turn; reliability 0.78; 43% of snaps |
| 4 | Game get-off | 🟢 | Reliability 0.97, on almost every snap |
| 5 | Speed retention / flatten / turn → apex | ⚫ | Unreliable in every version tried |
| 6 | Link A: bend → time to pressure | 🔴→🟡 | Circular as written; a landmark design fixes it |
| 7 | Link A: get-off × bend interaction | 🟡 | 6,676 snaps have both; use the same landmark design |
| 8 | Link B: hoop → game bend | 🟠 | 25–31 players; underpowered |
| 9 | Link B: shrinkage and disattenuation | 🟡 | Doable; the hoop reliability itself rests on 10 players |
| 10 | Link C: hoop vs. 3-cone and shuttle | ⚫ | Only 6 players have both times |
| 11 | Rusher categories (2×2) | 🟡 | Hoop axis is noisy; label only clear-cut players |
| 12 | Exploratory: arm length / wingspan | 🟢 | All 66 DE/OLB have the measurements |
| 13 | Exploratory: left vs. right turns | 🟡 | Game side only; 20 players have enough turns on both sides |
| 14 | Exploratory: mass-adjusted force | 🟢 | Weight for everyone; just a rescale |
| 15 | Reliability analyses | 🟢 | Already done in feasibility |
| 16 | Visualizations | 🟡 | All feasible; the path overlay is unconvincing, use a ranking plot |
| 17 | Contact flag (limitations) | ⚫ | The deceleration-spike flag fires on only 0.5% of turn snaps |
| 18 | Stretch: tackle-relative subsample | 🟢 | 26 rushers with 25+ turn snaps against a cohort tackle |
| 19 | Stretch: expected-pressure model | ⚫ | No QB, ball, or blocker tracking |
| 20 | Stretch: counter-move capacity | ⚫ | 7 relevant players have shuttle tracking |
| 21 | Competition fit and logistics | 🟢 / ❓ | The theme fits well; deadline and judging rules not yet published |

---

## 0. Data and environment 🟢

- **The data is clean.** All expected columns are present (one is misspelled, which is harmless). Both tracking sources
  are a clean 10 Hz, with no unmatched games (§1, §4).
- **The pipeline is fast.** Raw CSVs → parquet takes about 10 s, and every feasibility script runs in under 15 s.
- **The modelling tools are available:**
  - R 3.8 `survival` supports Cox models with a player frailty (random effect) term.
  - R `lme4` 2.0 supports a discrete-time hazard model with player random effects.
  - Python `statsmodels` is installed. `lifelines` isn't installed, but it is a pure-Python wheel that installs on
    Python 3.14.
  - Python's `statsmodels` Cox model has **no** random effects, so do Link A in R, or as a discrete-time logistic
    model.
- **Animation tools:** `ffmpeg` and `imageio` are missing. Make animations as GIFs with Pillow, which is installed,
  or as interactive Plotly HTML, or install ffmpeg. Not a blocker.

## 1. Hoop pipeline 🟠

- **It builds fine.** The course is fixed (a figure-8 with radius ≈ 1.3 yd, same position in all 3 years).
  Bend = s·dψ/dt on the clockwise loop with a 2 yd/s speed floor (§3, §9.1).
- **The risk is noise, not feasibility.**
  - Best-case reliability is about 0.5–0.6, measured on just 10 repeat players.
  - Players differ by only 6%.
  - 2025 values are shifted, so standardize within draft year.
- **No way around it:** most players have one attempt, and no other repeatable arc drill exists. `BACK_PEDAL_AND_REACT`
  has real arcs but one attempt per player (§9.2).

## 2–4. Game pipeline 🟢 / 🟡

- **Normalization works.** The line of scrimmage comes from the yardline fields; 94% of rushers sit on the defense's
  side at the snap. "Toward the pocket" means toward the middle of the field, which matches the true ball side on
  99.3% of snaps where a cohort center reveals it (§7, §9.3).
- **The turn window needs the 20°/s definition.** At 45°/s only 13% of snaps qualify; at 20°/s, 43%, about 6,800
  regular-season snaps.
- **Game bend is a credible player measure:**
  - Reliability is 0.78, and it holds at 0.78 when splitting by game instead of by snap, so it isn't a same-game
    artifact.
  - From one season to the next, r = 0.47.
  - 17 of 33 rushers are clearly above or below the cohort average.
  - It isn't just speed (speed explains about half of the differences between players) or alignment width (r = 0.16).
  - The ordering looks sensible. Will McDonald, Chop Robinson and Jack Sawyer are at the top; Braden Fiske, Marshawn
    Kneeland and Robert Beal at the bottom.
- **Small known bug:** the start-of-turn heading check in script 12 can be off by a full 360°. It changes only 0.2% of
  turns, but fix it when the pipeline is rebuilt.
- **Get-off:** reliability 0.97 on 88–100% of snaps (§9.3).

## 5. Phases to cut ⚫

| Phase | Best reliability seen | Problem |
|---|---:|---|
| Hoop speed retention | ≈ 0 | No consistency at all (§9.1) |
| Game speed retention | 0.46 (per-degree swings −0.39 to 0.74) | Unstable across definitions (§9.3) |
| Heading change after apex | 0.08 | Noise |
| Turn start → apex time | 0.58 | Below bar |
| Combine 40 get-off | 0.39–0.53 | Below bar; the tracked 40 starts mid-motion (§9.2) |

**What's left:** get-off → snap-to-turn timing → bend. That is still a coherent three-phase story for the
"where he wins" bars.

## 6. Link A: game bend → time to pressure 🔴→🟡

**The data is there:**
- 15,843 regular-season EDGE rush snaps from DE/OLB, with 1,742 pressures (11.0%) and 253 sacks.
- Snaps without pressure need an end time to be treated as censored. 99.6% have a pass, sack or run event to use
  (median 2.7 s). `dropback_duration` is empty for defenders, so use the events.
- 62% of pressures arrive after 2.5 s, so on most snaps bend is measured well before any pressure.

**The problem is circularity.** A turn is found on 64% of pressure snaps vs. 40% of non-pressure snaps. Pressure
means reaching the QB, and that requires turning toward him. If bend is summarized over the whole rush, Link A will
"find" bend predicting pressure even if bend skill doesn't matter.

**Fix: landmark analysis.** Measure bend only from a turn that has started by a fixed time *L*. Keep only snaps with
no pressure by *L*, then model pressure after *L*:

| Landmark L | Snaps at risk | …with an early turn | Pressures after L among them | Players with 10+ such pressures |
|---|---:|---:|---:|---:|
| 1.5 s | 15,818 | 2,611 (17%) | 429 | 11 |
| **2.0 s** | **15,645** | **4,761 (30%)** | **692** | **16** |

At L = 2.0 s there are about 700 events, which is enough for a play-level model with player random effects. Also
report a player-level version (player bend vs. player pressure rate) as a sanity check. A time-varying-covariate Cox
model is the more advanced alternative.

## 7. Get-off × bend interaction 🟡

6,676 snaps have both measures. Use the same landmark restriction. The interaction will be noisier than the main
effect, so present it as secondary.

## 8–9. Link B: hoop → game bend 🟠

- **Players available:** 31 with hoop tracking and 100+ rush snaps, or 25 with 50+ turn snaps (§9.3, §9.4).
- **Power:** observed r ≈ true r × √(0.55 × 0.78) ≈ 0.65 × true r. At n = 31 the smallest reliably detectable
  observed r is about 0.49, so only a true r of about 0.74 or more would show up.
- **Empirical Bayes shrinkage works.** Shrinkage factors average 0.84, so most players' estimates are already stable.
- **Disattenuation is fragile.** The hoop reliability comes from 10 players (95% CI 0.20–0.93). Report a range, not a
  single corrected value.
- **Regime mismatch:** the hoop is a tight turn at 2–4 yd/s, while game turns are wider and faster (≈ 4 yd/s). It's
  the same quantity in a different regime, so say so.
- **Not a derailer** as long as the write-up treats a weak Link B as an expected, explainable result, which the outline
  already plans.

## 10. Link C ⚫

Only 6 of the 31 Link B players have both official 3-cone and shuttle times (8 have 3-cone alone). Cut it, or reduce
it to one descriptive sentence.

## 11. Rusher categories 🟡

With hoop reliability about 0.5, a player near the middle of the hoop axis could easily flip quadrants on a re-test.
Plot shrunken estimates with uncertainty bars, and name only players clearly away from both cut lines.

## 12–14. Exploratory 🟢 / 🟡

- **Arm length / wingspan:** present for all 66 DE/OLB. The outline's example, **Mike Green, is not in the data**;
  pick a cohort player.
- **Left vs. right:**
  - In games, the rusher's side is known.
  - 20 of 33 players have 25+ turn snaps on *both* sides; 13 have 50+.
  - Most players favor one side (median 66% of turns on their main side), so side and player overlap.
  - The hoop can't do left vs. right: its two loops are different tasks (§9.1).
- **Mass-adjusted force:** weight exists for everyone. Note it is just bend × weight, so it has the same reliability.

## 15. Reliability 🟢

Already done: test-retest, split-half, split by game and by season. "How many rush snaps until bend is stable" can be
answered from these. "How many hoop reps" can't: nobody ran more than 2.

## 16. Visualizations 🟡

| Visual | Feasible? | Note |
|---|:-:|---|
| Animated high- vs. low-bend rush | 🟢 | Pick specific clean snaps. Only cohort players are on screen, usually no blockers or QB. GIF via Pillow, or Plotly. |
| Hoop vs. game bend scatter | 🟢 | 25–31 points |
| 3-cone vs. game bend panel | ⚫ | About 8 points |
| Phase timing bars | 🟡 | Use get-off, snap → turn, bend |
| Rusher profile cards | 🟢 | Show only metrics with reliability ≥ 0.6 |
| **Add:** player ranking with confidence intervals | 🟢 | Our most convincing figure so far. 17 of 33 rushers clearly differ from average. |
| Overlay of top vs. bottom rushers' paths | ⚠️ | Tried it. The visible difference is mostly that top rushers get deeper (speed), not arc shape. Don't lead with it. |

## 17. Limitations: contact flag ⚫

The plan was to flag snaps with sudden deceleration as "contact" and re-run without them. A deceleration spike before
the turn (< −4 yd/s²) shows up on only **0.5%** of turn snaps, so the flag barely changes anything and wouldn't catch
most blocks. Use the tackle-relative subsample (below) as the contact sensitivity check instead, and state "blockers
are not tracked" as a plain limitation.

## 18–20. Stretch goals

- **Tackle-relative subsample 🟢:** under the current conventions, 5,800 rush snaps (37%) have a cohort tackle on the
  field; 2,507 of them have a turn; 26 rushers have 25+ such turn snaps. This is enough for a robustness check.
- **Frame-level expected pressure ⚫:** needs QB, ball and blocker positions, which aren't tracked.
- **Counter-move capacity ⚫:** only 7 Link B players have shuttle tracking, and "inside move" detection is untested.

## 21. Competition fit and logistics 🟢 / ❓

- **The theme fits.** The 2027 Big Data Bowl asks which pre-draft measurements and traits are most closely tied to NFL
  success. The data is the 2023–25 Combines plus in-game tracking for the same players. Defensive linemen are one of
  the five position groups. Finalists present at the 2027 Combine.
- **There are two tracks:** Undergraduate/Graduate (all-student groups; verification may be required) and Open.
- **Unknown, and could matter:** the submission deadline, the platform (Kaggle hosted past years but isn't confirmed),
  the format (past years used a notebook with word and figure limits), and the judging criteria. **Check these as soon
  as the competition page is live**, especially any word limit. Our story already has several parts.

Sources: [SVG announcement](https://www.sportsvideo.org/2026/10/08/nfl-announces-ninth-annual-big-data-bowl-powered-by-aws/),
[Front Office Sports](https://frontofficesports.com/article/nfl-data-competition-will-focus-on-what-matters-at-scouting-combine/),
[NFL Big Data Bowl page](https://operations.nfl.com/gameday/analytics/big-data-bowl).

---

## Decisions the group needs to make

1. **Main story:** lead with game bend (reliable, presentable) and the landmark Link A, with Link B as the
   Combine-to-NFL test and its reliability caveat? Or lead with Link B and accept a likely weak result?
2. **Name:** call the game metric "rush-path bend" or "arc tightness" rather than "turning the corner"?
3. **Cuts:** agree to drop Link C, speed retention, flatten (heading), turn → apex, 40 get-off, the contact flag and
   the expected-pressure stretch goal.
4. **Link A tooling:** R (`survival` with frailty) or a discrete-time logistic hazard model. Pick one early.
5. **Landmark time:** 2.0 s, with 1.5 s as a sensitivity check.

## If we started tomorrow: suggested order

1. Fix the small heading-wrap bug, then freeze the game turn definition (20°/s, ≥ 3 yd/s, ≥ 0.3 s).
2. Build per-player game profiles (get-off, snap → turn, bend) with shrinkage, and the ranking plot.
3. Run Link A with the landmark design.
4. Run Link B with the reliability-limited framing.
5. Visuals: ranking plot, example-snap animations, phase bars, profile cards.
6. Exploratory pieces and tackle-relative robustness, if time allows.
