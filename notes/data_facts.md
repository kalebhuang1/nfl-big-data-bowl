# Data facts worth remembering

Kept from the October feasibility rounds (the old reports were removed; they're in git history before the EDA
commit). These are facts about the data and the measurements that still apply to the current outline.

## The data

- **Only cohort players are tracked**: 510 drafted players, about 4 per play. No QB, ball, or non-cohort blockers.
  There are no QBs in the cohort at all (see `eda/report.md` §1 for the pocket proxy).
- **`EDGE` is the edge-rusher alignment.** The `OLB` *alignment* label is used for off-ball defenders.
- **For DL, `blitzing == True` means "rushed the passer"**; `False` means dropped into coverage.
- **`time_to_pressure` is blank when there was no pressure** (blank = no pressure, not missing).
  `time_to_qb_hurry` duplicates it.
- **Tracking is clean 10 Hz** in both the Combine and games. Every rush snap has a `ball_snap` event.
- **Preseason is about 19% of rush snaps.** We use the regular season only.
- **Play normalization:** the LOS comes from the yardline fields (the ball isn't tracked). "Inside" = toward the field
  center, which matches the true ball side 99.3% of the time where a cohort center is on the field.
- **One column is misspelled:** `visitor_team_win_probility_added`.
- **There is no field-surface information.**

## Measurement conventions

- **Lateral acceleration = speed × turning rate (s·dψ/dt)**, never v²/R. In the hoop, v²/R overstates it by about 2×
  and tracks the true value poorly (r = 0.41).
- **Standardize Combine metrics within draft year** (and drill/turn direction). 2025 hoop values run about 0.3 yd/s²
  lower, and 2023–24 Combine positions are rounded to 0.1 ft.
- **`o` (orientation) has a fixed per-player offset** of −9° to +20°, even when running straight. Don't read
  `o − dir` as shoulder turn without correcting for it.

## Combine drills for edge rushers

| Drill | DE/OLB | Notes |
|---|---:|---|
| Pass rush drill | 66 (59 twice) | Most game-like arc (~77°, radius ≈ 4.6 yd, ≈ 4.5 yd/s). The two attempts bend opposite ways. Bend reliability ≈ 0.55. |
| Run the hoop | 62 (6 twice) | A figure-8 around two ~1.3 yd hoops at 2–4 yd/s. The two loops are different tasks. Bend reliability ≈ 0.5–0.6. |
| Body control | 60 (once) | A short dip around a point, then a sprint. Reliability unknown. |
| 10-yd split (official) | 53 | Best Combine get-off measure. Tracked 40-yd starts are unreliable (0.39–0.53), because tracking starts mid-motion. |
| 3-cone / shuttle (official) | few | Only about 6 edge rushers with game snaps have both. |

**Power can't be measured from tracking.** Use the vertical, broad jump and bench press instead.
