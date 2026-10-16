# Combine drills for edge rushers: bend, acceleration, power

**Question:** besides the hoop, which Combine drills that DE/OLB ran can measure bend (lateral/centripetal
acceleration), acceleration (get-off/burst) or power? Can any of them strengthen the hoop?

**Short answer:** the **pass rush drill** is a second bend test, and a more game-like one. It agrees with the hoop
(r = 0.42 across 109 players; about 0.79 after correcting for measurement noise). Combining the two gives a more
reliable Combine bend score. No tracking drill can measure power; use the official jumps and bench press for that.

These were one-off checks on the cached data. Lateral acceleration = speed × turning rate; values are standardized
within draft year (and turn direction) before comparing players. Section numbers (§) refer to `report.md`.

---

## Bend: lateral / centripetal acceleration

| Drill | DE/OLB who ran it | What the path looks like | Verdict |
|---|---|---|---|
| **Pass rush drill** ⭐ | **66** (59 ran it twice) | Burst from a stance, a ~77° arc around a corner (radius ≈ 4.6 yd) at ≈ 4.5 yd/s, then a sprint out. A player's two attempts bend opposite ways (99% of pairs). | **Best bend drill.** Most game-like, best coverage. |
| **Hoop** | 62 (6 twice) | Figure-8 around two small hoops (radius ≈ 1.3 yd) at 2–4 yd/s (§3) | Useful, but tight and slow |
| **Body control drill** | 60 (once) | A short dip around a point, then a sprint (top ≈ 8.5 yd/s) | Curved and fast. Possible third bend measure; reliability unknown. |
| Back-pedal and react | 53 (once) | Back-pedal, then a ~3 yd U-turn at ≈ 4 yd/s (§9.2) | Real arc, but a coverage-style movement |
| 3-cone (tracked) | 26 | Includes a tight turn around the last cone | Too few edge players |
| Short-zone breaks / flat wheel | 34 / 20 (mostly OLBs) | Wide coverage arcs | Coverage drills, not rush movement |

### Pass rush drill reliability (two attempts, 106 players)

| Feature | Attempt-to-attempt r | Reliability of 2-attempt average | Between-player spread |
|---|---:|---:|---:|
| Lateral acceleration (90th pct) | 0.38 | **0.55** | 8% |
| Turn radius | 0.41 | **0.59** | 12% |
| Mean speed through the arc | 0.37 | 0.54 | 8% |
| Entry speed | 0.29 | 0.44 | 19% |
| Minimum speed | 0.26 | 0.41 | 19% |
| Arc time | 0.24 | 0.39 | 16% |
| Peak acceleration at start | 0.17 | 0.29 | 10% |
| Get-off distance in first 0.5 s | 0.11 | 0.19 | 12% |

The two attempts bend in opposite directions, so this is a *cross-direction* retest. That's a tougher test than
repeating the same turn, so these numbers are conservative. Bend reliability is similar to the hoop's (≈ 0.5–0.6,
§9.1), but it's estimated on 106 players instead of 10, so it's far more trustworthy.

### Does the pass rush drill validate the hoop?

| Comparison (109 players who ran both) | r | 95% CI |
|---|---:|---|
| Hoop lateral accel vs. pass rush drill lateral accel | **0.42** | 0.25–0.56 |
| Hoop lateral accel vs. pass rush drill turn radius | −0.02 | – |

- After correcting for each drill's noise (hoop reliability ≈ 0.5, pass rush drill ≈ 0.55), the lateral-acceleration
  correlation is about **0.79**. The two drills largely measure the **same underlying ability**: how hard a player can
  turn at speed.
- Turn radius does not carry over. The shared trait is lateral acceleration, not how tight the path is.

---

## Acceleration: get-off and burst

| Measure | DE/OLB | Verdict |
|---|---:|---|
| **10-yd split (official time)** | 53 | Best Combine get-off option. Reliability can't be checked (one official value). |
| 40-yd dash, tracked first 0.5 s | 52 (46 twice) | Unreliable (0.39–0.53). Tracking starts mid-motion (§9.2). |
| Pass rush drill start | 66 | Unreliable (0.19–0.29) |
| Front-start wave drill | 62 (once) | Hard starts and stops (peak accel ≈ 6.5, decel ≈ 6.9 yd/s²): change of direction, not pure get-off |
| Four-bag agility | 60 (once) | Bag footwork, then an angled sprint |
| Short shuttle (tracked) | 22 | Biggest accelerations (≈ 7.5 yd/s²) but few edge players |

For games, `player_get_off` and distance/speed at 0.5 s are very reliable (0.97, §9.3).

---

## Power

**No tracking drill can measure power,** because tracking records position, not force.

- The **run-and-club drill** (62 DE/OLB, once) is the power-move drill. In tracking it's just a slow weave (top
  ≈ 5.8 yd/s), so the club itself is invisible.
- **Use the official measures:** vertical jump (56 of 66 DE/OLB), broad jump (53), bench press (35).
- A tracking-based proxy would be **weight × acceleration** (force) or **weight × acceleration × speed** (power).
  Weight exists for all 66, but the acceleration part is unreliable.

---

## What this changes for the project

1. **Build a Combine bend composite:** the hoop's clockwise loop plus both pass rush drill attempts, each standardized
   within draft year and turn direction.
   - Three measurements that agree at about 0.4 average to a reliability of roughly **0.65–0.7**, versus about 0.5
     for the hoop alone.
   - Covers 62–66 DE/OLB.
   - Add the body control drill if it lines up with the other two (not yet checked).
2. **Link B (Combine → game bend) improves but stays limited.** The composite raises Combine-side reliability. The
   game side still has only about 31 players with enough snaps, so this eases the power problem rather than solving it.
3. **Left vs. right becomes possible at the Combine.** The pass rush drill's mirrored attempts give each player one
   bend each way. The hoop can't do this, because its two loops are different tasks (§9.1).
4. **Get-off categories:** use game get-off plus the official 10-yd split, not tracked Combine get-off.
5. **Framing:** present the hoop as one of two agreeing bend tests rather than a standalone "clean" test.

**Open checks:** the body control drill's agreement with the hoop and pass rush drill. Also whether the LB version of
the pass rush drill (4 OLBs) matches the DL version closely enough to pool.
