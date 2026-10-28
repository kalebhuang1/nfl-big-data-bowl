"""Ghost QB v1: predict where the (untracked) QB is at time t, then rebuild expected pressure around it.

Leakage rules (see report):
- Inputs are only things known at time t that no defender's post-snap movement can change: formation, receiver
  alignment, down, distance, field position, every tracked player's position AT THE SNAP, and time since snap.
- Targets are the only QB locations we can observe: the sacker's position at a sack event (on top of the QB) and
  the rusher's position when a pressure is logged (~2 yd short of the QB), pushed c yd further along his direction
  of travel. c is chosen on held-out sacks. All tracked DL contribute targets, not just edge rushers.
- Everything is nested leave-one-season-out: when season C is scored, neither the ghost QB nor the xP model has
  seen any target from C, and the ghost QB used to build xP training features for A came from season B only.
Coordinates: d = yd past the LOS toward the QB; yn = yd across the field (normalised so offence moves the same way).
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

from common import CACHE, DT, FIELD_MID, KEY, POCKET_DEPTH, POCKET_INSIDE, load, los_x, md, write

PLAY = ["game_id", "play_id"]
SHIFTS = (0.0, 1.0, 2.0)
CAT = ["offense_formation", "receiver_alignment"]
GT = ["game_tracking_2023", "game_tracking_2024", "game_tracking_2025"]

# --- rush snaps (all tracked DL, regular season) -----------------------------------------------------------------
r = load("pass_rush_snaps")
r = r[r.season_type.eq("REG")].copy()
r["los"] = los_x(r.play_direction, r.yardline_side, r.yardline_number, r.possession_team)
r["to_goal"] = np.where(r.yardline_side.eq(r.possession_team), 100 - r.yardline_number, r.yardline_number)
left = {k: v for k, v in r.drop_duplicates(PLAY).set_index(PLAY).play_direction.eq("left").items()}
los = r.drop_duplicates(PLAY).set_index(PLAY).los


def norm(df: pd.DataFrame) -> pd.DataFrame:
    """Add d (yd past LOS toward the QB) and yn (across-field, direction-normalised) to tracking rows."""
    lf = np.array([left[k] for k in zip(df.game_id, df.play_id)])
    lo = los.reindex(pd.MultiIndex.from_arrays([df.game_id, df.play_id])).values
    return df.assign(d=np.where(lf, df.x - lo, lo - df.x), yn=np.where(lf, 53.3 - df.y, df.y),
                     dirn=np.where(lf, (df.dir + 180) % 360, df.dir))


# --- pre-snap context: every tracked player's position at the snap --------------------------------------------------
pl = load("players", ["nfl_id", "nfl_position"])
team = load("player_play", ["game_id", "play_id", "nfl_id", "team_abbr", "possession_team"])
snap = pd.concat([load(f, ["game_id", "play_id", "nfl_id", "x", "y", "dir", "event"]).query("event == 'ball_snap'")
                  .merge(r[PLAY].drop_duplicates(), on=PLAY) for f in GT], ignore_index=True)
snap = norm(snap.merge(pl, on="nfl_id").merge(team, on=["game_id", "play_id", "nfl_id"]))
snap["offense"] = snap.team_abbr.eq(snap.possession_team)
OL = snap[snap.offense & snap.nfl_position.isin(["C", "G", "T"])]
TE = snap[snap.offense & snap.nfl_position.eq("TE") & (snap.d.abs() < 3)]
DL = snap[~snap.offense & snap.nfl_position.isin(["DE", "OLB", "DT", "NT"]) & (snap.d.abs() < 3)]
play_ctx = pd.DataFrame({
    "c_y": OL[OL.nfl_position.eq("C")].groupby(PLAY).yn.mean(),
    "ol_mean_y": OL.groupby(PLAY).yn.mean(), "ol_n": OL.groupby(PLAY).size(),
    "ol_min_y": OL.groupby(PLAY).yn.min(), "ol_max_y": OL.groupby(PLAY).yn.max(),
    "te_y": TE.groupby(PLAY).yn.mean(),
    "dl_min_y": DL.groupby(PLAY).yn.min(), "dl_max_y": DL.groupby(PLAY).yn.max(), "dl_n": DL.groupby(PLAY).size(),
}).reset_index()
rusher0 = snap[KEY + ["yn", "d"]].rename(columns={"yn": "r_y0", "d": "r_d0"})
ctx = (r[KEY + ["offense_formation", "receiver_alignment", "down", "yards_to_go", "to_goal", "season"]]
       .merge(rusher0, on=KEY).merge(play_ctx, on=PLAY, how="left"))
ctx["r_off_mid"] = ctx.r_y0 - FIELD_MID
ctx["side"] = np.where(ctx.r_y0 <= FIELD_MID, 1.0, -1.0)
for c in CAT:
    ctx[c] = ctx[c].astype("category")
FEATS = ["offense_formation", "receiver_alignment", "down", "yards_to_go", "to_goal", "r_y0", "r_d0", "r_off_mid",
         "c_y", "ol_mean_y", "ol_n", "ol_min_y", "ol_max_y", "te_y", "dl_min_y", "dl_max_y", "dl_n", "t"]

# --- targets ----------------------------------------------------------------------------------------------------------
fr = norm(load("pass_rush_frames").merge(r[KEY + ["sack", "time_to_pressure"]], on=KEY).sort_values(KEY + ["time"]))
fr["i"] = fr.groupby(KEY).cumcount()
fr = fr.merge(fr[fr.event.eq("ball_snap")].groupby(KEY).i.first().rename("i0"), on=KEY)
fr["t"] = ((fr.i - fr.i0) * DT).round(1)
sk = fr[(fr.sack > 0) & fr.event.isin(["qb_sack", "qb_strip_sack"]) & (fr.t > 0)].groupby(KEY).first().reset_index()
pr = fr[fr.time_to_pressure.notna() & ((fr.t - fr.time_to_pressure).abs() < 0.05)].copy()
pr = pr[~pr.set_index(KEY).index.isin(sk.set_index(KEY).index)]
sk["kind"], pr["kind"] = "sack", "pressure"
TG = pd.concat([sk, pr], ignore_index=True)[KEY + ["t", "d", "yn", "dirn", "kind"]].merge(ctx, on=KEY)
TG["ud"], TG["uy"] = -np.sin(np.radians(TG.dirn)), np.cos(np.radians(TG.dirn))   # unit direction of travel


def targets(T: pd.DataFrame, c: float) -> pd.DataFrame:
    shift = np.where(T.kind.eq("pressure"), c, 0.0)
    return T.assign(gd=T.d + shift * T.ud, gy=T.yn + shift * T.uy)


GP = dict(objective="regression_l1", learning_rate=0.03, num_leaves=15, min_child_samples=40, subsample=0.8,
          subsample_freq=1, colsample_bytree=0.8, verbose=-1)


def fit(T: pd.DataFrame):
    return {k: lgb.train(GP, lgb.Dataset(T[FEATS], T[k]), num_boost_round=300) for k in ("gd", "gy")}


def predict(m, X: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({k: m[k].predict(X[FEATS]) for k in ("gd", "gy")}, index=X.index)


# --- 1. ghost accuracy on held-out sacks --------------------------------------------------------------------------
seasons = sorted(TG.season.unique())
acc = []
for c in SHIFTS:
    for s in seasons:
        tr, te = targets(TG[TG.season != s], c), TG[(TG.season == s) & TG.kind.eq("sack")]
        p = predict(fit(tr), te)
        edge_pts = TG[(TG.season != s)].merge(r[KEY + ["lined_up_position"]], on=KEY)
        e = edge_pts[edge_pts.kind.eq("pressure") & edge_pts.lined_up_position.eq("EDGE")]
        base_d, base_i = (e.d.median(), ((e.yn - e.r_y0) * e.side).median()) if c == 0 else (None, None)
        row = {"shift_c": c, "season": s, "sacks": len(te), "ghost depth MAE": (te.d - p.gd).abs().mean(),
               "ghost side MAE": (te.yn - p.gy).abs().mean()}
        if c == 0:
            row.update({"fixed-spot depth MAE": (te.d - base_d).abs().mean(),
                        "fixed-spot side MAE": (te.yn - (te.r_y0 + te.side * base_i)).abs().mean()})
        acc.append(row)
acc = pd.DataFrame(acc)
acc_sum = acc.groupby("shift_c")[[c for c in acc.columns if "MAE" in c]].mean()
C_BEST = acc_sum["ghost side MAE"].add(acc_sum["ghost depth MAE"]).idxmin()

# --- 2. xP with the ghost QB (nested leave-one-season-out) --------------------------------------------------------
F = load("eda_frames", KEY + ["t", "d", "inside", "s", "phi", "t_stop", "time_to_pressure"])
F = F[(F.t >= 0.5) & (F.t <= F.t_stop + 1e-9) & (F.t <= 6.0)].merge(ctx, on=KEY)
F["y"] = ((F.time_to_pressure > F.t + 1e-9) & (F.time_to_pressure <= F.t + 1.0 + 1e-9)).astype(int)
F["yn"] = F.r_y0 + F.inside * F.side
v_up, v_in = F.s * np.cos(np.radians(F.phi)), F.s * np.sin(np.radians(F.phi))


def rel_feats(gd, g_in) -> pd.DataFrame:
    """Distance, closing speed and heading error toward a QB location given in the rusher's (d, inside) frame."""
    to = np.c_[gd - F.d, g_in - F.inside]
    dist = np.hypot(*to.T)
    close = (v_up * to[:, 0] + v_in * to[:, 1]) / np.maximum(dist, 1e-6)
    aim = np.degrees(np.arctan2(to[:, 1], to[:, 0]))
    return pd.DataFrame({"dist": dist, "close": close, "aim_err": np.abs((F.phi - aim + 180) % 360 - 180),
                         "d": F.d, "inside": F.inside, "s": F.s, "t": F.t}, index=F.index)


RUSH = [F.game_id, F.play_id, F.nfl_id]


def strain_feats(X: pd.DataFrame) -> pd.DataFrame:
    """STRAIN-style inputs (Nguyen, Yurko & Matthews 2023) from the same distances, current and past frames only."""
    gap_close = -(X.dist - X.dist.groupby(RUSH).shift(1)) / DT          # how fast the gap is shrinking (yd/s)
    strain = gap_close / np.maximum(X.dist, 1.0)
    smooth = strain.groupby(RUSH).transform(lambda v: v.rolling(5, min_periods=1).mean())
    return X.assign(strain=strain, strain_05s=smooth, strain_trend=smooth - smooth.groupby(RUSH).shift(5),
                    sec_to_qb=(X.dist / np.maximum(gap_close, 0.1)).clip(upper=10))


def ghost_for(train_seasons, idx) -> pd.DataFrame:
    m = fit(targets(TG[TG.season.isin(train_seasons)], C_BEST))
    p = predict(m, F.loc[idx])
    return p.assign(g_in=(p.gy - F.loc[idx, "r_y0"]) * F.loc[idx, "side"])


XP = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_child_samples=200, subsample=0.8,
          subsample_freq=1, colsample_bytree=0.9, verbose=-1)
res, oof = [], {}
for s in seasons:
    tr_s = [x for x in seasons if x != s]
    te_idx, tr_idx = F.index[F.season == s], F.index[F.season != s]
    # ghost features: each training season scored by a ghost fit on the other training season only
    g = pd.concat([ghost_for([b for b in tr_s if b != a], F.index[F.season == a]) for a in tr_s]
                  + [ghost_for(tr_s, te_idx)])
    X_ghost = rel_feats(g.gd.reindex(F.index).values, g.g_in.reindex(F.index).values)
    # fixed spot, constants from the training seasons' edge pressures
    e = TG[TG.season.isin(tr_s) & TG.kind.eq("pressure")].merge(r[KEY + ["lined_up_position"]], on=KEY)
    e = e[e.lined_up_position.eq("EDGE")]
    X_fixed = rel_feats(np.full(len(F), e.d.median()), np.full(len(F), ((e.yn - e.r_y0) * e.side).median()))
    X_ctx = X_fixed.join(F[[f for f in FEATS if f not in ("t",)]])     # fixed spot + the same pre-snap context
    for name, X in [("fixed spot (current)", X_fixed), ("fixed spot + pre-snap context", X_ctx),
                    ("ghost QB", X_ghost), ("ghost QB + STRAIN features", strain_feats(X_ghost))]:
        mdl = lgb.train(XP, lgb.Dataset(X.loc[tr_idx], F.loc[tr_idx, "y"]), num_boost_round=300)
        p = mdl.predict(X.loc[te_idx])
        oof.setdefault(name, pd.Series(np.nan, index=F.index)).loc[te_idx] = p
        res.append({"model": name, "held-out season": s, "AUC": roc_auc_score(F.loc[te_idx, "y"], p),
                    "Brier": brier_score_loss(F.loc[te_idx, "y"], p)})
res = pd.DataFrame(res)

S = load("eda_snaps", KEY + ["pressure"])
sep = []
for name, p in oof.items():
    pk = F[KEY].assign(xp=p).groupby(KEY).xp.max().reset_index().merge(S, on=KEY)
    last = F.assign(xp=p)[(F.time_to_pressure - F.t).round(1).eq(0.1)].xp
    sep.append({"model": name, "median peak xP, pressure rushes": pk[pk.pressure].xp.median(),
                "median peak xP, other rushes": pk[~pk.pressure].xp.median(),
                "median xP 0.1 s before pressure": last.median()})
sep = pd.DataFrame(sep)
pd.DataFrame(oof).assign(**{k: F[k] for k in KEY + ["t"]}).to_parquet(CACHE / "eda_xp_ghost.parquet")

# --- 3. held-out ghost location for every frame of every edge rush, snap to play end (used by 05) ------------------
A = load("eda_frames", KEY + ["t"]).merge(ctx, on=KEY)
loc = []
for s in seasons:
    a = A[A.season == s]
    p = predict(fit(targets(TG[TG.season != s], C_BEST)), a)
    loc.append(a[KEY + ["t"]].assign(gd=p.gd.values, g_in=((p.gy - a.r_y0) * a.side).values))
pd.concat(loc, ignore_index=True).to_parquet(CACHE / "eda_ghost_loc.parquet")

imp = fit(targets(TG, C_BEST))
gain = pd.DataFrame({k: pd.Series(m.feature_importance("gain"), index=FEATS) for k, m in imp.items()})
gain = (gain / gain.sum()).sort_values("gy", ascending=False)

lines = ["# Ghost QB v1\n",
         f"Targets: {int(TG.kind.eq('sack').sum())} sack spots + {int(TG.kind.eq('pressure').sum())} pressure spots "
         "(all tracked DL, regular season). Inputs are pre-snap / snap-time only, plus time since snap. Nested "
         "leave-one-season-out throughout.\n",
         "## 1. Where is the QB? Error on held-out sacks (yd)\n",
         "Pressure spots are pushed c yd along the rusher's direction of travel before training. The fixed spot is "
         "the current rule (7.25 yd deep, 3.7 yd inside the rusher), refit on the other seasons.\n",
         md(acc_sum, floatfmt=".2f"), "\n", f"Chosen c = {C_BEST:.0f} yd.\n",
         "By season:\n", md(acc, index=False, floatfmt=".2f"), "\n",
         "## 2. Expected pressure with each QB location (held-out seasons)\n",
         md(res.pivot(index="model", columns="held-out season", values="AUC").assign(
             mean=lambda d: d.mean(axis=1)), floatfmt=".3f"), "\n",
         "Brier:\n", md(res.pivot(index="model", columns="held-out season", values="Brier"), floatfmt=".4f"), "\n",
         "Separation:\n", md(sep, index=False, floatfmt=".3f"), "\n",
         "## Ghost QB inputs by importance (share of gain)\n", md(gain, floatfmt=".2f"), "\n"]
write("04_ghost_qb.md", "\n".join(lines))
