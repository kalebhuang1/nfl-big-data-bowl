"""Section 5: plays where a cohort offensive tackle and a cohort edge rusher (other team) are both on the field."""
import numpy as np
import pandas as pd

from common import CACHE, load, md_table, write

rush = pd.read_parquet(CACHE / "pass_rush_snaps.parquet")
pp = load("player_play", ["game_id", "play_id", "nfl_id", "team_abbr", "lined_up_position", "pass_result",
                          "play_nullified_by_penalty", "possession_team"])
pl = load("players", ["nfl_id", "nfl_position", "display_name"])
games = load("games", ["game_id", "season_type"])

# cohort tackles lined up at T on the offence
ot = pp[pp.lined_up_position.eq("T") & pp.team_abbr.eq(pp.possession_team)][["game_id", "play_id", "nfl_id"]]
ot = ot.rename(columns={"nfl_id": "ot_id"})

er = rush[rush.nfl_position.isin(["DE", "OLB"])][["game_id", "play_id", "nfl_id", "lined_up_position", "season_type"]]
pairs = er.merge(ot, on=["game_id", "play_id"])  # different teams by construction (OT on offence, rusher on defence)

# Alignment at the snap: is the tackle the man directly across?
fr = pd.read_parquet(CACHE / "pass_rush_frames.parquet", columns=["game_id", "play_id", "nfl_id", "x", "y", "event"])
snap_r = fr[fr.event.eq("ball_snap")].drop_duplicates(["game_id", "play_id", "nfl_id"])[["game_id", "play_id", "nfl_id", "x", "y"]]
ot_frames = []
for f in ["game_tracking_2023", "game_tracking_2024", "game_tracking_2025"]:
    g = load(f, ["game_id", "play_id", "nfl_id", "x", "y", "event"])
    g = g[g.event.eq("ball_snap")].drop_duplicates(["game_id", "play_id", "nfl_id"])
    ot_frames.append(g.merge(ot, left_on=["game_id", "play_id", "nfl_id"], right_on=["game_id", "play_id", "ot_id"])
                     [["game_id", "play_id", "ot_id", "x", "y"]])
snap_t = pd.concat(ot_frames)
pairs = (pairs.merge(snap_r, on=["game_id", "play_id", "nfl_id"], how="left")
         .merge(snap_t, on=["game_id", "play_id", "ot_id"], how="left", suffixes=("_r", "_t")))
pairs["dy"] = (pairs.y_r - pairs.y_t).abs()
pairs["dx"] = (pairs.x_r - pairs.x_t).abs()
pairs["across"] = (pairs.dy <= 2.5) & (pairs.dx <= 3.0)

n_plays_rush = er.drop_duplicates(["game_id", "play_id"]).shape[0]
summ = pd.DataFrame({
    "edge-rusher snaps (DE/OLB)": [len(er), er.nfl_id.nunique()],
    "…with a cohort OT on the other side": [pairs.drop_duplicates(["game_id", "play_id", "nfl_id"]).shape[0],
                                           pairs.nfl_id.nunique()],
    "…OT aligned directly across at snap (|Δy| ≤ 2.5, |Δx| ≤ 3 yd)": [
        pairs[pairs.across].drop_duplicates(["game_id", "play_id", "nfl_id"]).shape[0],
        pairs[pairs.across].nfl_id.nunique()],
}, index=["player-snaps", "distinct rushers"]).T

per = pairs.groupby("nfl_id").agg(any_ot=("game_id", "size"), across=("across", "sum"))
thr = pd.DataFrame({f"≥{t} snaps": [(per.any_ot >= t).sum(), (per.across >= t).sum()] for t in [1, 10, 25, 50]},
                   index=["rushers w/ any cohort OT on field", "rushers w/ cohort OT directly across"])
dyq = pairs.dy.describe(percentiles=[.1, .25, .5, .75, .9])[["count", "10%", "25%", "50%", "75%", "90%"]]
out = ["## 5. Opponent visibility\n",
       "Game tracking contains **only cohort players** (median ~4 tracked players per play; no ball, no QB, no "
       "non-cohort linemen). A rusher's blocker is therefore visible only when that blocker is also in the cohort.\n",
       f"Cohort tackles on offence at `T`: {ot.ot_id.nunique()} players, {len(ot):,} player-snaps (all plays).\n",
       md_table(summ.astype(int)), "\n",
       "Per-rusher counts of tackle-visible pass-rush snaps:\n", md_table(thr.astype(int)), "\n",
       "Lateral gap |Δy| at the snap between rusher and the cohort tackle (yd):\n",
       md_table(dyq.to_frame().T, index=False), "\n",
       f"(The |Δy| count exceeds the snap count because {len(pairs) - pairs.drop_duplicates(['game_id', 'play_id', 'nfl_id']).shape[0]:,} "
       "snaps have both cohort tackles on the field.)\n",
       f"A tackle-relative subsample is feasible: {summ.iloc[1, 0] / summ.iloc[0, 0]:.0%} of DE/OLB pass-rush snaps "
       f"have a cohort tackle on the field, and {summ.iloc[2, 0] / summ.iloc[0, 0]:.0%} have one aligned directly "
       f"across. {(per.across >= 25).sum()} rushers have ≥ 25 directly-across snaps. It is a selected sample "
       "(opponents are young tackles only), so use it as a robustness check rather than the main analysis.\n"]
write("s5_opponent.md", "\n".join(out))
