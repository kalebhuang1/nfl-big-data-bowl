"""Stitch every generated section into feasibility/report_full.md (the appendix behind the hand-written report.md)."""
from common import FEAS, OUT

INTRO = """# Feasibility report: full tables (appendix)

This is the complete machine-generated output. The readable version is `feasibility/report.md`.

## About this data

NFL Big Data Bowl 2027. Data: the 9 competition CSVs in `nfl-big-data-bowl-2027/` (untouched). Every number below is
produced by `feasibility/scripts/` (run `00_cache.py` first, which streams the CSVs into typed parquet in `cache/`,
then `01`–`08` and `10`–`13`, then `09_build_report.py`). No models are fitted.

**Contents:** Round 1: 1 Schema · 2 Combine drill coverage · 3 Hoop geometry · 4 Game pass-rush snaps ·
5 Opponent visibility · 6 Key table · 7 Example trajectories · 8 Extra: game-bend stability · Summary (round 1).
Round 2: 9 Can each outline metric be measured reliably? (9.1 hoop loops · 9.2 other drills and 40 get-off ·
9.3 game metrics · 9.4 other outline inputs · 9.5 summary). The outline-by-outline verdicts are in `feasibility/outline_mapping.md`.
"""

SUMMARY = """## Summary (round 1, plain language)

**Is the hoop → game bend sample big enough? Yes, by count.** 45 DE/OLB have hoop tracking *and* 100+ pass-rush
snaps, against a target of 25. It stays above 25 under stricter cuts: 36 without preseason, 39 counting only snaps
aligned at EDGE, 33 at 200+ snaps. Adding DTs raises it to 70. Single draft classes are too small (the 2025 class
has only 10), so pool the three years. Using 3-cone tracking instead of the hoop gives only 20 DE/OLB, below target.

**But 45 players only detects fairly strong relationships.** At n = 45, a correlation needs to be about 0.41 to be
detected 80% of the time. Measurement noise shrinks the correlation you observe: with hoop reliability around 0.6
and game reliability around 0.96, an observed 0.41 corresponds to a true correlation of about 0.54. Plan the analysis
around that.

**Weakest link: the hoop measurement itself.**
- 99 of 109 hoop runners ran it once. Only 10 players have a retest, and only 5 of them are in the key intersection.
  The retest correlation for the recommended metric is r = 0.74, but its 95% interval runs from 0.20 to 0.93. The
  clockwise and counter-clockwise halves of the same attempt agree at only r = 0.27.
- Players barely differ on it. The attempt-level 90th-percentile lateral acceleration has a between-player SD of only
  0.37 yd/s² (about 6% of the mean), while the gap between one player's two attempts averages 0.25 yd/s².
- There is a combine-year shift. The recommended hoop metric is 0.29 yd/s² lower in 2025 (about one between-player
  SD), and 2025 positions are stored at a different precision. Standardise hoop metrics within draft year.
- The hoop is a tight, slow turn (radius ≈ 1.3 yd at 2–4 yd/s). Game rushes bend at higher speed over wider arcs. The
  same metric averages 6.0 yd/s² in the hoop vs 2.5 yd/s² over a whole game rush, so the two are not on one scale.

Runner-up: game tracking contains **only cohort players**. There is no ball, no QB and no blockers unless the blocker
is also a 2023–25 draftee. The line of scrimmage has to come from `player_play` (it checks out). A tackle-relative
analysis is possible on the 36% of DE/OLB snaps where a cohort tackle is on the field.

**Surprises**
1. **The hoop drill is a figure-8, not a circle.** One clockwise lobe and one counter-clockwise lobe, then a sprint
   out, so every attempt tests both directions. The hoop size is effectively fixed (fitted radius ≈ 1.3 yd, CV ≈ 12%,
   same course position in all three years).
2. **s²/R is the wrong way to compute lateral acceleration, even with R known.** Players do not run a constant radius.
   They are fastest on the straighter entry and exit, so s²/R roughly doubles the true value. s·dψ/dt agrees with a
   positions-only estimate (r = 0.91, ratio 1.00) and with the NGS `a` column at the apex. Use s·dψ/dt; it also works
   in games, where R is unknown.
3. **Game bend looks like a stable player trait.** A player's odd and even snaps agree at r = 0.92 (48 DE/OLB), and
   the snap-level metric tracks pressure: 4% pressure in the bottom fifth vs 27% in the top fifth. This is promising
   but confounded: longer plays and chasing the QB add turning, and alignment or role may drive the player-level
   stability.
4. **Some columns are coded in ways you need to know.**
   - `time_to_pressure` is null exactly when there was no pressure; null means "no pressure", not missing.
   - `time_to_qb_hurry` duplicates `time_to_pressure`.
   - For DL, `blitzing` means "rushed the passer".
   - The `OLB` alignment label is almost never an edge rusher; `EDGE` is.
5. **Preseason is about 19% of pass-rush snaps.** It is included in `games.csv`, so no tracked game is missing from
   `games.csv`.
6. **Small data-quality points:**
   - The `visitor_team_win_probility_added` typo is real.
   - 11k play descriptions contain line breaks, so `wc -l` overstates `player_play` rows.
   - 2023–24 combine positions are rounded to 1/30 yd (0.1 ft); 2025 positions are not.
   - The tracking is clean 10 Hz: only 8 irregular gaps in 22M rows.

**Before modelling:**
- Measure game bend over the turn itself, not the whole rush. For example, take the frames where the rusher's heading
  swings toward the QB side after crossing the tackle's depth, or the top-k turning frames.
- Report hoop metrics per lobe.
- Use the 10 retest players only as a reliability estimate.
- Correct the hoop → game correlation for attenuation.
- Treat the cohort-tackle subsample as a robustness check.
"""

ROUND2_HEAD = """## 9. Round 2: can each outline metric be measured reliably?

Scope is measurability only: coverage (how many players and snaps) and reliability (does a player look the same
twice). Nothing here relates a combine metric to a game metric, or any metric to pressure.

Conventions for this round:
- Lateral acceleration = s · |dψ/dt| (heading unwrapped, Savitzky-Golay smoothed), never s²/R.
- Game data is regular season only; preseason and postseason counts are reported separately.
- A rush snap is a DE/OLB on a pass play, `lined_up_position == 'EDGE'`, not nullified by penalty.
- Combine metrics are z-scored within draft year before any correlation.

A reliability of 0.6 or more and a between-player spread of 10% or more of the mean are used as rough "usable" bars.
"""

ROUND2_SUMMARY = """### 9.5 Round 2 summary

**Measurable and reliable:**
- **Game get-off.** `player_get_off`, distance at 0.5 s and speed at 0.5 s are available on 88–100% of rush snaps,
  with split-half reliability 0.97.
- **Game bend** (p90 lateral acceleration in the turn window) has reliability 0.78, but only on snaps where a turn
  window exists.
- **Snap → turn timing** has reliability 0.84 with the loose turn definition.

**Measurable but thin:** the game turn window itself.
- With the outline's 3 yd/s floor and the 2.5 s cap, a 45°/s turn is found on only 13% of rush snaps. That leaves
  12 hoop players with 50+ turn snaps (7 with 100+).
- A 20°/s threshold raises coverage to 43%, giving 25 hoop players with 50+ turn snaps (18 with 100+).
- Typical rushes rotate at about 15°/s, and pressure arrives at a median 2.8 s, so the 2.5 s cap also removes late
  turns.

**Not reliable as defined:**
- **Every hoop loop feature.**
  - The best is the clockwise loop's p90 lateral acceleration: cw-vs-ccw reliability 0.48 and retest r 0.62, but
    only 10 players and a 6% spread.
  - Hoop speed retention shows no reliability at all.
  - The two loops are different tasks, so cw vs ccw is a weak stand-in for a retest.
- **Speed retention in games** (0.30–0.74, unstable across definitions).
- **Heading change after the apex** (≤ 0.08).
- **Turn start → apex timing** (0.47–0.58).
- **40-yard get-off** (retest 0.39–0.53 for 42 DE/OLB).

**Measurable but unverified:** the o − dir gap after the apex. It is reliable (0.85) but available on only 5–22%
of snaps, and every player has a fixed o − dir offset even when running straight.

**Not measurable:**
- Stopwatch baselines for Link C. Only 6 of the 31 Link B players have both an official 3-cone and an official
  shuttle time (8 have the 3-cone alone).
- Ground friction. The competition data has no surface field.
- Repeatable curved drills other than the hoop. `BACK_PEDAL_AND_REACT` contains real arcs and covers 53 DE/OLB, but
  each player ran it once.
- The sample under the new conventions is smaller than in round 1. 33 DE/OLB have 100+ regular-season EDGE rush
  snaps (31 with hoop tracking), compared with 45 in round 1, which included preseason and all alignments.
"""

parts = [INTRO]
for f in ["s1_schema.md", "s2_combine.md", "s3_hoop.md", "s4_snaps.md", "s5_opponent.md", "s6_key_table.md",
          "s7_traj.md", "s8_game_bend.md"]:
    parts.append((OUT / f).read_text())
parts.append(SUMMARY)
parts.append(ROUND2_HEAD)
for f in ["s9a_hoop_loops.md", "s9b_drills.md", "s9c_game.md", "s9d_inputs.md"]:
    parts.append((OUT / f).read_text())
parts.append(ROUND2_SUMMARY)
(FEAS / "report_full.md").write_text("\n\n".join(parts))
print(f"wrote {FEAS / 'report_full.md'}")
