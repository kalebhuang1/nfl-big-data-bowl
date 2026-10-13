"""Stitch the section outputs into feasibility/report.md."""
from common import FEAS, OUT

INTRO = """# Feasibility report: Combine hoop bend → game bend → pressure

NFL Big Data Bowl 2027. Data: the 9 competition CSVs in `nfl-big-data-bowl-2027/` (untouched). Every number below is
produced by `feasibility/scripts/` (run `00_cache.py` first, which streams the CSVs into typed parquet in `cache/`,
then `01`–`08`, then `09_build_report.py`). No models are fitted.

**Contents:** 1 Schema · 2 Combine drill coverage · 3 Hoop geometry · 4 Game pass-rush snaps · 5 Opponent visibility ·
6 Key table · 7 Example trajectories · 8 Extra: game-bend stability · Summary
"""

SUMMARY = """## Summary (plain language)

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

parts = [INTRO]
for f in ["s1_schema.md", "s2_combine.md", "s3_hoop.md", "s4_snaps.md", "s5_opponent.md", "s6_key_table.md",
          "s7_traj.md", "s8_game_bend.md"]:
    parts.append((OUT / f).read_text())
parts.append(SUMMARY)
(FEAS / "report.md").write_text("\n\n".join(parts))
print(f"wrote {FEAS / 'report.md'}")
