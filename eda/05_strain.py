"""STRAIN (Nguyen, Yurko & Matthews 2023) without a tracked QB, compared head to head with expected pressure and the
Edge Speed Score.

STRAIN(t) = -(change in rusher-QB distance per second) / distance: how fast the rusher closes in, relative to how
far away he is. 1 / STRAIN = seconds to reach the QB at the current rate. It needs no model, only a QB location; we
use our fixed spot and the held-out ghost QB (from 04). Distance is floored (1 or 2 yd) so STRAIN can't blow up when
the rusher reaches the estimated spot (our QB location is only good to ~2 yd). Smoothed versions average STRAIN over
the current and previous frames only (never future frames). As in the paper, frames run from the snap until the
pass, sack or scramble, and a player's STRAIN is the mean over all his frames, except that player measures stop at
DEAD_AFTER (3.0 s), after which the ghost QB is unreliable. xP models are season-held-out (04).
Comparisons:
1. Frame level: how well each signal flags a pressure in the next 1 s (AUC).
2. Player level: repeatability, agreement with pressure rate, and the paper's key test - does a metric measured on
   one stretch of a player's rushes predict his pressure rate on a LATER stretch? Two versions: first half -> second
   half of each player's rushes in game order, and season -> next season.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from common import CACHE, DEAD_AFTER, DT, KEY, load, md, rush_speed_adj, rush_xp, write

MIN_SNAPS = 100
MIN_SEASON = 50
VARIANTS = {"raw, 1-yd floor": (1.0, 1), "raw, 2-yd floor": (2.0, 1), "smoothed 0.3 s, 1-yd floor": (1.0, 3),
            "smoothed 0.5 s, 1-yd floor": (1.0, 5), "smoothed 0.5 s, 2-yd floor": (2.0, 5)}
MAIN = "smoothed 0.5 s, 1-yd floor"

F = load("eda_frames", KEY + ["t", "d", "inside", "dist_p", "s", "t_end", "t_stop", "time_to_pressure"])
F = F.merge(load("eda_ghost_loc"), on=KEY + ["t"]).sort_values(KEY + ["t"]).reset_index(drop=True)
F["dist_g"] = np.hypot(F.gd - F.d, F.g_in - F.inside)
g = F.groupby(KEY, sort=False)
cols = {}
for qb, dcol in [("fixed", "dist_p"), ("ghost", "dist_g")]:
    closing = -(F[dcol] - g[dcol].shift(1)) / DT
    F[f"closing_{qb}"] = closing
    for v, (floor, k) in VARIANTS.items():
        raw = closing / np.maximum(F[dcol], floor)
        c = f"strain|{qb}|{v}"
        F[c] = raw if k == 1 else raw.groupby([F.game_id, F.play_id, F.nfl_id]).transform(
            lambda x: x.rolling(k, min_periods=1).mean())
        cols[c] = (qb, v)

# --- 1. frame level -------------------------------------------------------------------------------------------------
X = load("eda_xp_ghost").rename(columns={"fixed spot (current)": "xp_fixed", "ghost QB": "xp_ghost",
                                        "ghost QB + STRAIN features": "xp_synth"})
M = X[KEY + ["t", "xp_fixed", "xp_ghost", "xp_synth"]].merge(F, on=KEY + ["t"])
M["y"] = ((M.time_to_pressure > M.t + 1e-9) & (M.time_to_pressure <= M.t + 1.0 + 1e-9)).astype(int)
M = M.dropna(subset=list(cols))
frame = [{"signal": "distance to QB spot (closer = higher)", "fixed spot": roc_auc_score(M.y, -M.dist_p),
          "ghost QB": roc_auc_score(M.y, -M.dist_g)}]
for v in VARIANTS:
    frame.append({"signal": f"STRAIN, {v}", "fixed spot": roc_auc_score(M.y, M[f"strain|fixed|{v}"]),
                  "ghost QB": roc_auc_score(M.y, M[f"strain|ghost|{v}"])})
frame.append({"signal": "xP (trained model)", "fixed spot": roc_auc_score(M.y, M.xp_fixed),
              "ghost QB": roc_auc_score(M.y, M.xp_ghost)})
frame.append({"signal": "xP + STRAIN features (trained model)", "fixed spot": np.nan,
              "ghost QB": roc_auc_score(M.y, M.xp_synth)})
frame = pd.DataFrame(frame)

# --- 2. player level ------------------------------------------------------------------------------------------------
S = load("eda_snaps", KEY + ["pressure", "season", "speed_0p5", "L2.0_turn_speed"])
alive = F[(F.t > 0) & (F.t <= F.t_end + 1e-9) & (F.t <= DEAD_AFTER + 1e-9)]
SC = {"strain_fixed": f"strain|fixed|{MAIN}", "strain_ghost": f"strain|ghost|{MAIN}"}
rush = alive.groupby(KEY).agg(**{f"{k}_sum": (c, "sum") for k, c in SC.items()}, frames=("t", "size")).reset_index()
pk = X[X.t <= DEAD_AFTER + 1e-9].groupby(KEY)[["xp_fixed", "xp_ghost", "xp_synth"]].max().add_prefix(
    "peak_").reset_index()
R = S.merge(rush, on=KEY).merge(pk, on=KEY, how="left").merge(rush_xp()[KEY + ["xp_rise"]], on=KEY, how="left").merge(
    rush_speed_adj(), on=KEY, how="left")
R = R.sort_values(["game_id", "play_id"])

METRICS = {"pressure rate (actual)": "pressure", "STRAIN, fixed spot": "strain_fixed",
           "STRAIN, ghost QB": "strain_ghost", "peak xP, fixed spot": "peak_xp_fixed",
           "peak xP, ghost QB": "peak_xp_ghost", "peak xP + STRAIN features": "peak_xp_synth",
           "xP rise (official xP)": "xp_rise",
           "Rush Threat Score (STRAIN + xP blend)": "blend", "Edge Speed Score": "speed_score"}


def player(d: pd.DataFrame) -> pd.DataFrame:
    """Per-player values. STRAIN is averaged over frames (as in the paper), the rest over rushes. The Edge Speed
    Score is rebuilt from just these rushes (equal-weight z of get-off and sustained speed, adjusted for down and distance; 06's light shrinkage is
    skipped, it moves 100+-rush players by < 5%)."""
    a = d.groupby("nfl_id").agg(pressure=("pressure", "mean"), peak_xp_fixed=("peak_xp_fixed", "mean"),
                                peak_xp_ghost=("peak_xp_ghost", "mean"), peak_xp_synth=("peak_xp_synth", "mean"),
                                xp_rise=("xp_rise", "mean"),
                                getoff=("getoff_adj", "mean"),
                                sustain=("sustained_adj", "mean"), n=("frames", "sum"),
                                **{f"{k}_sum": (f"{k}_sum", "sum") for k in SC})
    for k in SC:
        a[k] = a[f"{k}_sum"] / a.n
    z = lambda v: (v - v.mean()) / v.std()
    a["speed_score"] = 50 + 10 * z((z(a.getoff) + z(a.sustain)) / 2)
    a["blend"] = 50 + 10 * z((z(a.strain_ghost) + z(a.peak_xp_synth)) / 2)     # Rush Threat Score
    return a


def table(early: pd.DataFrame, late: pd.DataFrame, same: pd.DataFrame | None, halves=None) -> pd.DataFrame:
    rows = []
    for lab, c in METRICS.items():
        e, l = early[c], late[c]
        row = {"metric": lab, "same metric, early vs later": e.corr(l),
               "early metric → LATER pressure rate": e.corr(late.pressure)}
        if same is not None:
            row["r with pressure rate (same rushes)"] = same[c].corr(same.pressure) if c != "pressure" else np.nan
        if halves is not None:
            r_ = halves[0][c].corr(halves[1][c])
            row = {"metric": lab, "repeatability (odd vs even rushes)": 2 * r_ / (1 + r_), **row}
        rows.append(row)
    return pd.DataFrame(rows).drop(columns="metric").set_index(pd.Index([r["metric"] for r in rows]))


# (a) first half -> second half of each player's rushes, players with 100+ rushes
Q = R[R.nfl_id.isin(R.groupby("nfl_id").size().loc[lambda v: v >= MIN_SNAPS].index)].copy()
Q["alt"] = Q.groupby("nfl_id").cumcount() % 2
Q["late"] = (Q.groupby("nfl_id").cumcount() >= Q.groupby("nfl_id").pressure.transform("size") / 2).astype(int)
halves_tbl = table(player(Q[Q.late == 0]), player(Q[Q.late == 1]), player(Q),
                   [player(Q[Q.alt == h]) for h in (0, 1)])

# (b) season -> next season, players with 50+ rushes in both seasons
ps = {s: player(R[R.season == s]).loc[lambda d, s=s: R[R.season == s].groupby("nfl_id").size()
                                     .reindex(d.index).ge(MIN_SEASON)] for s in sorted(R.season.unique())}
pairs = [(ps[s], ps[s + 1]) for s in sorted(ps) if s + 1 in ps]
early = pd.concat([a.loc[a.index.intersection(b.index)] for a, b in pairs], ignore_index=True)
late = pd.concat([b.loc[a.index.intersection(b.index)] for a, b in pairs], ignore_index=True)
n_players = len(set().union(*[set(a.index.intersection(b.index)) for a, b in pairs]))
season_tbl = table(early, late, None)

# saved for the explainer figures and the leaderboard (09)
F[KEY + ["t", "dist_g", "closing_ghost", f"strain|ghost|{MAIN}"]].rename(
    columns={f"strain|ghost|{MAIN}": "strain"}).to_parquet(CACHE / "eda_strain_frames.parquet")
player(Q)[["strain_ghost", "peak_xp_synth", "xp_rise", "blend", "pressure"]].to_parquet(CACHE / "eda_strain_players.parquet")
pd.concat({"halves": halves_tbl, "seasons": season_tbl}).to_parquet(CACHE / "eda_strain_tables.parquet")

lines = ["# STRAIN vs. expected pressure vs. Edge Speed Score\n",
         "STRAIN variants differ in the distance floor and in smoothing (average of the current and previous frames, "
         "never future ones). xP and ghost QB are season-held-out (04).\n",
         "## 1. Frame level: flagging a pressure in the next 1 s (AUC)\n",
         f"{len(M):,} frames (the same frames xP is scored on).\n", md(frame, index=False, floatfmt=".3f"), "\n",
         f"Player-level STRAIN below uses: **{MAIN}**.\n",
         "## 2a. Player level: first half → second half of each player's rushes\n",
         f"{Q.nfl_id.nunique()} DE/OLB with {MIN_SNAPS}+ rushes; rushes in game order, split in half. For reference, "
         "the STRAIN paper (QB tracked) reports r = 0.63 with pressure rate, 0.85 early-vs-later stability, and 0.32 "
         "for early STRAIN → later pressure rate (vs 0.10 for pressure rate itself).\n",
         md(halves_tbl, floatfmt=".2f"), "\n",
         "## 2b. Player level: one season → the next season\n",
         f"{len(early)} season-to-season pairs from {n_players} DE/OLB with {MIN_SEASON}+ rushes in both seasons "
         "(a player can appear twice, so the pairs are not fully independent).\n",
         md(season_tbl, floatfmt=".2f"), "\n"]
write("05_strain.md", "\n".join(lines))
