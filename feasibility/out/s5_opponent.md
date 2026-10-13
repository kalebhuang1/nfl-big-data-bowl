## 5. Opponent visibility

Game tracking contains **only cohort players** (median ~4 tracked players per play; no ball, no QB, no non-cohort linemen). A rusher's blocker is therefore visible only when that blocker is also in the cohort.

Cohort tackles on offence at `T`: 64 players, 42,851 player-snaps (all plays).

|                                                               |   player-snaps |   distinct rushers |
|:--------------------------------------------------------------|---------------:|-------------------:|
| edge-rusher snaps (DE/OLB)                                    |          22099 |                 63 |
| …with a cohort OT on the other side                           |           7887 |                 62 |
| …OT aligned directly across at snap (|Δy| ≤ 2.5, |Δx| ≤ 3 yd) |           2449 |                 59 |


Per-rusher counts of tackle-visible pass-rush snaps:

|                                      |   ≥1 snaps |   ≥10 snaps |   ≥25 snaps |   ≥50 snaps |
|:-------------------------------------|-----------:|------------:|------------:|------------:|
| rushers w/ any cohort OT on field    |         62 |          57 |          52 |          46 |
| rushers w/ cohort OT directly across |         59 |          46 |          32 |          20 |


Lateral gap |Δy| at the snap between rusher and the cohort tackle (yd):

|   count |   10% |   25% |   50% |   75% |   90% |
|--------:|------:|------:|------:|------:|------:|
| 8696.00 |  1.29 |  2.37 |  3.97 |  8.66 |  9.45 |


(The |Δy| count exceeds the snap count because 809 snaps have both cohort tackles on the field.)

A tackle-relative subsample is feasible: 36% of DE/OLB pass-rush snaps have a cohort tackle on the field, and 11% have one aligned directly across. 32 rushers have ≥ 25 directly-across snaps. It is a selected sample (opponents are young tackles only), so use it as a robustness check rather than the main analysis.
