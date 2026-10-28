"""Prototype frame-by-frame expected pressure (xP) without a tracked QB, then a turning -> xP test.

xP(t) = P(pressure within the next 1.0 s | rusher state at t), using only position/velocity relative to the pocket
proxy, depth, speed and time since snap. Turning (lateral acceleration) is deliberately *not* an input, so the test
asks: when a rusher turns inside over [t, t + 0.5 s], does his xP rise more than from where he started?
Frames from 0.5 s after the snap until the rush ends (pass, sack, scramble, or pressure).
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

from common import CACHE, KEY, load, md, write

HORIZON = 1.0
STATE = ["dist_p", "close_p", "aim_err", "d", "inside", "s", "t"]

F = load("eda_frames")
F = F[(F.t >= 0.5) & (F.t <= F.t_stop + 1e-9) & (F.t <= 6.0)].copy()
F["y"] = (F.time_to_pressure > F.t + 1e-9) & (F.time_to_pressure <= F.t + HORIZON + 1e-9)
F["y"] = F.y.astype(int)

oof = np.zeros(len(F))
params = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_child_samples=200, subsample=0.8,
              subsample_freq=1, colsample_bytree=0.9, verbose=-1)
for tr, te in GroupKFold(5).split(F, F.y, F.game_id):
    m = lgb.train(params, lgb.Dataset(F.iloc[tr][STATE], F.iloc[tr].y), num_boost_round=300)
    oof[te] = m.predict(F.iloc[te][STATE])
F["xp"] = oof
auc, brier = roc_auc_score(F.y, F.xp), brier_score_loss(F.y, F.xp)
base_auc = {c: roc_auc_score(F.y, -F[c] if c in ("dist_p", "aim_err") else F[c]) for c in ["dist_p", "close_p", "t"]}
cal = F.assign(bin=pd.qcut(F.xp, 10, duplicates="drop")).groupby("bin", observed=True).agg(
    mean_xp=("xp", "mean"), observed=("y", "mean"), frames=("y", "size"))

# pressure snaps: does xP climb before the pressure?
S = load("eda_snaps")
F = F.merge(S[KEY + ["pressure"]], on=KEY)
F["t_to_p"] = (F.time_to_pressure - F.t).round(1)
climb = F[F.pressure].groupby("t_to_p").xp.mean().loc[lambda s: (s.index >= 0) & (s.index <= 3)]
nonp = F[~F.pressure].assign(t_left=(F.t_stop - F.t).round(1)).groupby("t_left").xp.mean().loc[lambda s: s.index <= 3]

# --- turning -> change in xP -------------------------------------------------------------------------------------
F = F.sort_values(KEY + ["t"]).reset_index(drop=True)
g = F.groupby(KEY, sort=False)
F["xp_next"] = g.xp.shift(-5)                 # 0.5 s later
F["alat_win"] = g.alat.transform(lambda v: v[::-1].rolling(5, min_periods=5).mean()[::-1])   # mean over [t, t+0.4]
F["s_win"] = g.s.transform(lambda v: v[::-1].rolling(5, min_periods=5).mean()[::-1])
W = F[F.xp_next.notna() & F.alat_win.notna() & (F.d > 0) & (F.s >= 3) & ((F.t * 10).round() % 5 == 0)].copy()
W["dxp"] = 100 * (W.xp_next - W.xp)
W["turn_bin"] = pd.cut(W.alat_win, [-np.inf, 0, 1, 2, 3, np.inf], labels=["away (<0)", "0–1", "1–2", "2–3", "3+"])
by_bin = W.groupby("turn_bin", observed=True).agg(windows=("dxp", "size"), mean_dxp_pp=("dxp", "mean"),
                                                   start_xp=("xp", "mean"))
W["z_alat"] = (W.alat_win - W.alat_win.mean()) / W.alat_win.std()
W["z_s"] = (W.s_win - W.s_win.mean()) / W.s_win.std()
W["xp100"] = 100 * W.xp
fits = {}
for name, f in [("turning only", "dxp ~ z_alat"), ("+ starting xP", "dxp ~ z_alat + xp100"),
                ("+ starting xP + speed + state", "dxp ~ z_alat + z_s + xp100 + dist_p + close_p + t"),
                ("+ player FE", "dxp ~ z_alat + z_s + xp100 + dist_p + close_p + t + C(nfl_id)")]:
    m = smf.ols(f, data=W).fit(cov_type="cluster", cov_kwds={"groups": W.game_id})
    lo, hi = m.conf_int().loc["z_alat"]
    fits[name] = {"Δ xP (pp) per SD of turning": m.params["z_alat"], "95% CI": f"{lo:+.2f} to {hi:+.2f}",
                  "p": m.pvalues["z_alat"]}
fits = pd.DataFrame(fits).T

lines = ["# Frame-level expected pressure with a pocket proxy\n",
         f"Frames: {len(F):,} from {F[KEY].drop_duplicates().shape[0]:,} rushes; label = pressure within the next "
         f"{HORIZON:.0f} s ({F.y.mean():.1%} of frames). Inputs: {', '.join(STATE)}. 5-fold CV grouped by game.\n",
         f"- **Out-of-fold AUC {auc:.3f}**, Brier {brier:.4f} (base rate Brier {F.y.mean() * (1 - F.y.mean()):.4f}).",
         "- Single-variable AUCs: " + ", ".join(f"{k} {v:.3f}" for k, v in base_auc.items()) + "\n",
         "Calibration (deciles of xP):\n", md(cal, floatfmt=".3f"), "\n",
         "Mean xP by time before the pressure (pressure snaps) vs time before the rush ends (no-pressure snaps):\n",
         md(pd.DataFrame({"pressure snaps": climb, "no-pressure snaps": nonp}).loc[[3.0, 2.0, 1.5, 1.0, 0.5, 0.1]],
            floatfmt=".3f"), "\n",
         "## Does turning inside raise xP?\n",
         f"Windows of 0.5 s that start past the LOS at ≥ 3 yd/s ({len(W):,}). Turning = mean lateral acceleration "
         "(yd/s², + = toward the inside) over the window. Δ xP = xP 0.5 s later minus xP now, in percentage points.\n",
         md(by_bin, floatfmt=".2f"), "\n",
         "Regression of Δ xP on turning (SEs clustered by game):\n", md(fits, floatfmt=".3f"), "\n"]
write("03_xp_frames.md", "\n".join(lines))
F[KEY + ["t", "xp"]].to_parquet(CACHE / "eda_xp_fixed.parquet")     # baseline; 04 builds the official xP
